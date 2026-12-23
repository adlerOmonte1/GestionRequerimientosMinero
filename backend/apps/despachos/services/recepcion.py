"""Confirmar la recepción línea por línea · HU06 CA1 y CA2 · CU-06.1 y CU-06.2 · RF29 y RF30
(ConfirmarRecepcion del D08).

Secuencia: docs/modulos/M05-recepcion-faltantes/diagramas/secuencia/CU-06.1-*

Se puede recibir por partes: lo que no se envía en la petición sigue pendiente, y el despacho pasa
a RECIBIDO cuando ya no queda nada.
"""

from django.db import transaction

from apps.atencion.services import traslado
from apps.despachos.models import Despacho, DespachoDetalle
from apps.despachos.repositories import DespachoRepositorio
from apps.mantenimiento.services.ordenes import aplicar_evento_de_despacho
from common.eventos import Accion, PublicadorEventos, publicador_global
from common.excepciones import SinPermiso, TransicionNoPermitida, ValidacionNegocio
from common.reloj import Reloj, reloj_del_sistema
from common.validadores import exigir_version

from .estados import MENSAJE_TRANSICION, siguiente_estado_del_despacho
from .eventos import evento_de_despacho
from .validadores import validar_linea_recibida

MENSAJE_OTRA_SEDE = "La recepción la confirma la sede a la que va el despacho."
MENSAJE_LINEA_AJENA = "Una de las líneas no es de este despacho: recárguelo."
MENSAJE_LINEA_RECIBIDA = "Una de las líneas ya se había recibido: recargue el despacho."
MENSAJE_SIN_LINEAS = "Marque al menos una línea recibida."


def exigir_sede_de_destino(despacho: Despacho, usuario) -> None:
    """CU-06.1: hacia la mina confirma la unidad minera; hacia la oficina, la oficina."""
    if not usuario.tiene_rol(despacho.sede_que_recibe):
        raise SinPermiso(MENSAJE_OTRA_SEDE)


def _emparejar_lineas(despacho: Despacho, lineas: list[dict]) -> list[tuple]:
    """[{'detalle': 7, …}] → [(detalle 7, lo que llegó, ya validado)]. Valida todo antes."""
    detalles = {detalle.pk: detalle for detalle in despacho.detalles.all()}
    if detalles and not lineas:
        raise ValidacionNegocio(MENSAJE_SIN_LINEAS, campo="lineas")
    parejas = []
    for linea in lineas:
        detalle = detalles.pop(linea["detalle"], None)
        if detalle is None:
            raise ValidacionNegocio(MENSAJE_LINEA_AJENA, campo="lineas")
        if detalle.estado_recepcion != DespachoDetalle.PENDIENTE:
            raise TransicionNoPermitida(MENSAJE_LINEA_RECIBIDA)
        parejas.append((detalle, validar_linea_recibida(detalle, linea)))
    return parejas


def _recibir_items(despacho, parejas: list[tuple], autor, momento) -> list[str]:
    """CA1.1 y CA1.3. Devuelve lo que faltó: ['Cemento (1)']."""
    de_items = [pareja for pareja in parejas if pareja[0].pedido_item_id is not None]
    items = traslado.bloquear_items([detalle.pedido_item_id for detalle, _ in de_items])
    faltantes = []
    for item, (detalle, llegada) in zip(items, de_items, strict=True):
        falto = detalle.cantidad_enviada - llegada["cantidad"]
        if falto > 0:
            faltantes.append(f"{item.descripcion} ({falto.normalize():f})")
        traslado.recibir_item(
            item,
            llegada["cantidad"],
            llegada["estado"] in DespachoDetalle.CON_OBSERVACION,
            autor,
            despacho_id=despacho.pk,
            comentario=llegada["comentario"],
            momento=momento,
        )
    return faltantes


def _recibir_equipos(despacho, parejas: list[tuple], autor, publicador, reloj) -> None:
    """HU07 CA4.2 y CA4.4: el equipo llega a la oficina o vuelve a operar en la mina."""
    for detalle, _ in parejas:
        if detalle.orden_mantenimiento_id is None:
            continue
        aplicar_evento_de_despacho(
            detalle.orden_mantenimiento,
            "recibir",
            autor,
            despacho_id=despacho.pk,
            comentario=despacho.codigo,
            publicador=publicador,
            reloj=reloj,
        )


def _anotar_en_las_lineas(parejas: list[tuple], autor, momento) -> None:
    for detalle, llegada in parejas:
        detalle.cantidad_recibida = llegada["cantidad"]
        detalle.estado_recepcion = llegada["estado"]
        detalle.comentario_recepcion = llegada["comentario"]
        detalle.fecha_recepcion = momento
        detalle.usuario_recepcion = autor
        detalle.save()


def _cerrar_si_ya_llego_todo(despacho: Despacho, momento) -> None:
    """CA1.6 y CU-05.4 CA4.3: la llegada es la de la primera recepción."""
    despacho.fecha_hora_llegada = despacho.fecha_hora_llegada or momento
    pendientes = despacho.detalles.filter(estado_recepcion=DespachoDetalle.PENDIENTE)
    if not pendientes.exists():
        despacho.estado = siguiente_estado_del_despacho(despacho.estado, "completar")
    despacho.version += 1
    despacho.save(update_fields=["fecha_hora_llegada", "estado", "version"])


def _publicar_recepcion(despacho, lineas: int, faltantes: list[str], autor, publicador) -> None:
    """CA1.1 y CA2.1. Con faltantes, el aviso es el del faltante y no el de la recepción."""
    hechos = {"faltantes": faltantes}
    publicador.publicar(
        evento_de_despacho(
            "RecepcionConfirmada",
            Accion.CAMBIAR_ESTADO,
            despacho,
            autor,
            hechos=hechos,
            valores_nuevos={
                "estado": despacho.estado,
                "lineas_recibidas": lineas,
                "faltantes": faltantes,
            },
        )
    )
    if faltantes:
        publicador.publicar(
            evento_de_despacho(
                "FaltanteRegistrado",
                Accion.CAMBIAR_ESTADO,
                despacho,
                autor,
                hechos=hechos,
                se_audita=False,  # ya quedó en la recepción
            )
        )


def confirmar_recepcion(
    despacho: Despacho,
    lineas: list[dict],
    autor,
    *,
    version: int,
    publicador: PublicadorEventos = publicador_global,
    reloj: Reloj = reloj_del_sistema,
) -> Despacho:
    """HU06 CA1.1 a CA1.6. `lineas`: [{detalle, cantidad_recibida, estado_recepcion,
    comentario}]. Un viaje sin carga se confirma con la lista vacía."""
    exigir_sede_de_destino(despacho, autor)
    momento = reloj.ahora()
    with transaction.atomic():
        despacho = DespachoRepositorio.bloquear(despacho.pk)
        exigir_version(despacho, version)
        if despacho.estado != Despacho.EN_TRANSITO:
            raise TransicionNoPermitida(MENSAJE_TRANSICION)
        parejas = _emparejar_lineas(despacho, lineas)
        faltantes = _recibir_items(despacho, parejas, autor, momento)
        _recibir_equipos(despacho, parejas, autor, publicador, reloj)
        _anotar_en_las_lineas(parejas, autor, momento)
        _cerrar_si_ya_llego_todo(despacho, momento)
        _publicar_recepcion(despacho, len(parejas), faltantes, autor, publicador)
    return despacho
