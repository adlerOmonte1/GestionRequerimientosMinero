"""Reportar una falla, cambiar de etapa y dar de baja · HU07 · CU-07.1 a CU-07.3 y CU-07.6 ·
RF32 a RF38, RN22, RN26.

Secuencias: docs/modulos/M06-mantenimiento-equipos/diagramas/secuencia/

Cada operación corre en una transacción: bloquea la orden, compara la versión, aplica la
transición del D03 §8.2, anota la línea de tiempo y publica el evento.
"""

from django.db import transaction

from apps.mantenimiento.models import HistorialEstadoOrden, OrdenMantenimiento
from apps.mantenimiento.repositories import EquipoRepositorio, OrdenRepositorio
from common.correlativo import generar_codigo
from common.eventos import Accion, PublicadorEventos, publicador_global
from common.excepciones import ValidacionNegocio
from common.reloj import Reloj, reloj_del_sistema
from common.validadores import exigir_version

from .estados import siguiente_estado_de_la_orden
from .eventos import evento_de_orden
from .validadores import (
    MENSAJE_EQUIPO_DE_BAJA,
    MENSAJE_ORDEN_ABIERTA,
    exigir_evento_de_etapa,
    validar_comentario,
    validar_motivo_de_baja,
    validar_reporte,
    validar_responsable,
    validar_taller,
)


def _anotar_historial(orden, estado_anterior, evento: str, autor, momento, **detalle) -> None:
    """CA2.1: de qué estado a cuál, quién, cuándo y con qué detalle."""
    HistorialEstadoOrden.objects.create(
        orden_mantenimiento=orden,
        estado_anterior=estado_anterior,
        estado_nuevo=orden.estado,
        evento=evento,
        usuario=autor,
        fecha_hora=momento,
        **detalle,
    )


def _exigir_equipo_disponible(equipo) -> None:
    """CA6.3 y CA1.3 (RN26): sin baja y sin otra orden abierta."""
    if not equipo.activo:
        raise ValidacionNegocio(MENSAJE_EQUIPO_DE_BAJA, campo="equipo")
    abierta = OrdenRepositorio.abierta_del_equipo(equipo.pk)
    if abierta is not None:
        mensaje = MENSAJE_ORDEN_ABIERTA.format(
            codigo=abierta.codigo, estado=abierta.get_estado_display()
        )
        raise ValidacionNegocio(mensaje, campo="equipo")


def reportar_falla(
    datos: dict,
    autor,
    *,
    publicador: PublicadorEventos = publicador_global,
    reloj: Reloj = reloj_del_sistema,
) -> OrdenMantenimiento:
    """CU-07.1 CA1.1: crea la orden MAN-AAAA-NNNNN en REPORTADO y avisa a la oficina."""
    ahora = reloj.ahora()
    campos = validar_reporte(datos, ahora)
    with transaction.atomic():
        equipo = EquipoRepositorio.bloquear(datos["equipo"].pk)
        _exigir_equipo_disponible(equipo)
        orden = OrdenMantenimiento.objects.create(
            codigo=generar_codigo("MAN", ahora),
            equipo=equipo,
            fecha_reporte=ahora,
            usuario_reporta=autor,
            **campos,
        )
        _anotar_historial(orden, None, "reportar", autor, ahora)
        hechos = {
            "falla": orden.falla_observada,
            "detiene_operacion": orden.detiene_operacion,
        }
        publicador.publicar(
            evento_de_orden(
                "FallaReportada",
                Accion.CREAR,
                orden,
                autor,
                hechos=hechos,
                valores_nuevos={"equipo": equipo.nombre_visible, "estado": orden.estado},
            )
        )
    return orden


def _guardar_nuevo_estado(orden, destino: str, momento) -> str:
    """Aplica el estado, cierra la orden si termina y devuelve el estado que tenía."""
    estado_anterior = orden.estado
    orden.estado = destino
    if destino in OrdenMantenimiento.ESTADOS_CERRADOS:
        orden.fecha_cierre = momento
    orden.version += 1
    orden.save()
    return estado_anterior


def _publicar_cambio_de_etapa(orden, estado_anterior: str, autor, publicador, comentario) -> None:
    """CA2.1: el aviso a los implicados y la auditoría."""
    publicador.publicar(
        evento_de_orden(
            "EtapaCambiada",
            Accion.CAMBIAR_ESTADO,
            orden,
            autor,
            hechos={"estado": orden.estado, "estado_nombre": orden.get_estado_display()},
            valores_anteriores={"estado": estado_anterior},
            valores_nuevos={"estado": orden.estado},
            motivo=comentario,
        )
    )


def cambiar_etapa(
    orden: OrdenMantenimiento,
    datos: dict,
    autor,
    *,
    version: int,
    publicador: PublicadorEventos = publicador_global,
    reloj: Reloj = reloj_del_sistema,
) -> OrdenMantenimiento:
    """CU-07.2 y CU-07.3: entregar al taller, recogerlo, enviarlo al almacén o resolverlo en la
    mina. `datos`: evento, comentario, taller_externo y responsable o responsable_tercero."""
    evento = datos.get("evento")
    exigir_evento_de_etapa(evento, autor)
    ahora = reloj.ahora()
    with transaction.atomic():
        orden = OrdenRepositorio.bloquear(orden.pk)
        exigir_version(orden, version)
        destino = siguiente_estado_de_la_orden(orden.estado, evento)
        comentario = validar_comentario(evento, datos.get("comentario"))
        responsable, tercero = validar_responsable(evento, datos)
        taller = validar_taller(evento, datos.get("taller_externo"))
        if taller is not None:
            orden.taller_externo = taller
        if evento == "recoger_del_taller":
            orden.comentario_recojo = comentario
        estado_anterior = _guardar_nuevo_estado(orden, destino, ahora)
        _anotar_historial(
            orden,
            estado_anterior,
            evento,
            autor,
            ahora,
            comentario=comentario,
            usuario_responsable=responsable,
            responsable_tercero=tercero,
            taller_externo=orden.taller_externo,
        )
        _publicar_cambio_de_etapa(orden, estado_anterior, autor, publicador, comentario)
    return orden


def dar_de_baja(
    orden: OrdenMantenimiento,
    datos: dict,
    autor,
    *,
    version: int,
    publicador: PublicadorEventos = publicador_global,
    reloj: Reloj = reloj_del_sistema,
) -> OrdenMantenimiento:
    """CU-07.6 CA6.1 y CA6.2: cierra la orden y desactiva el equipo, con motivo y responsable."""
    ahora = reloj.ahora()
    with transaction.atomic():
        orden = OrdenRepositorio.bloquear(orden.pk)
        exigir_version(orden, version)
        motivo = validar_motivo_de_baja(datos.get("motivo"))
        destino = siguiente_estado_de_la_orden(orden.estado, "dar_de_baja")
        responsable, tercero = validar_responsable("dar_de_baja", datos)
        estado_anterior = _guardar_nuevo_estado(orden, destino, ahora)
        _anotar_historial(
            orden,
            estado_anterior,
            "dar_de_baja",
            autor,
            ahora,
            comentario=motivo,
            usuario_responsable=responsable,
            responsable_tercero=tercero,
            taller_externo=orden.taller_externo,
        )
        equipo = EquipoRepositorio.bloquear(orden.equipo_id)
        equipo.activo = False
        equipo.fecha_baja = ahora
        equipo.motivo_baja = motivo
        equipo.save(update_fields=["activo", "fecha_baja", "motivo_baja"])
        publicador.publicar(
            evento_de_orden(
                "EquipoDadoDeBaja",
                Accion.CAMBIAR_ESTADO,
                orden,
                autor,
                valores_anteriores={"estado": estado_anterior},
                valores_nuevos={"estado": orden.estado},
                motivo=motivo,
            )
        )
    return orden


def aplicar_evento_de_despacho(
    orden: OrdenMantenimiento,
    evento: str,
    autor,
    *,
    despacho_id: int | None,
    comentario: str | None = None,
    publicador: PublicadorEventos = publicador_global,
    reloj: Reloj = reloj_del_sistema,
) -> OrdenMantenimiento:
    """CU-07.4: el despacho mueve el equipo («despachar», «recibir» o «anular_despacho»). Lo
    llama `despachos` (módulo 8) dentro de su transacción; los avisos los da el despacho.
    `comentario` es lo que se lee en el historial: 'DES-2026-00084 · AHK-712'."""
    ahora = reloj.ahora()
    with transaction.atomic():
        orden = OrdenRepositorio.bloquear(orden.pk)
        destino = siguiente_estado_de_la_orden(orden.estado, evento)
        estado_anterior = _guardar_nuevo_estado(orden, destino, ahora)
        _anotar_historial(
            orden,
            estado_anterior,
            evento,
            autor,
            ahora,
            comentario=comentario,
            despacho_id=despacho_id,
            taller_externo=orden.taller_externo,
        )
        publicador.publicar(
            evento_de_orden(
                "EquipoTrasladado",
                Accion.CAMBIAR_ESTADO,
                orden,
                autor,
                valores_anteriores={"estado": estado_anterior},
                valores_nuevos={"estado": orden.estado},
            )
        )
    return orden
