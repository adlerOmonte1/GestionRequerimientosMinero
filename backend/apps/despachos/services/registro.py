"""Registrar un despacho · HU05 · CU-05.2 · RF24, RF25 y RF36 (RegistrarDespacho del D08).

Secuencia: docs/modulos/M04-despacho-traslado/diagramas/secuencia/CU-05.2-*
"""

from django.db import transaction

from apps.atencion.services import traslado
from apps.despachos.models import Despacho, DespachoDetalle
from apps.mantenimiento.services.ordenes import aplicar_evento_de_despacho
from common.correlativo import generar_codigo
from common.eventos import Accion, PublicadorEventos, publicador_global
from common.excepciones import TransicionNoPermitida
from common.reloj import Reloj, reloj_del_sistema
from common.validadores import limpiar_texto

from .eventos import evento_de_despacho
from .validadores import exigir_sentido_permitido, validar_carga

MENSAJE_EQUIPO_EN_OTRA_ETAPA = "El equipo {codigo} no está listo para viajar en ese sentido."
ETAPA_AL_SALIR = {"HACIA_MINA": "EN_TRASLADO_A_MINA", "HACIA_OFICINA": "EN_TRASLADO_A_OFICINA"}


def _crear_despacho(viaje: dict, motivo_sin_carga, autor, momento) -> Despacho:
    vehiculo = viaje["vehiculo"]
    return Despacho.objects.create(
        codigo=generar_codigo("DES", momento),
        sentido=viaje["sentido"],
        vehiculo=vehiculo,
        chofer=viaje.get("chofer") or vehiculo.chofer_habitual,  # CA2.2
        fecha_hora_salida=viaje["fecha_hora_salida"],
        numero_bultos=viaje.get("numero_bultos"),
        observacion=limpiar_texto(viaje.get("observacion")),
        motivo_sin_carga=motivo_sin_carga,
        fecha_registro=momento,
        usuario_registro=autor,
    )


def _agregar_items(despacho: Despacho, filas: list[dict], autor, momento) -> None:
    """CA2.1, CA2.3 y CA2.5: cada ítem sale del almacén y su pedido se recalcula."""
    items = traslado.bloquear_items([fila["pedido_item_id"] for fila in filas])
    for item, fila in zip(items, filas, strict=True):
        traslado.despachar_item(
            item,
            fila["cantidad_enviada"],
            autor,
            despacho_id=despacho.pk,
            comentario=_describir_viaje(despacho),
            momento=momento,
        )
        DespachoDetalle.objects.create(
            despacho=despacho, pedido_item=item, cantidad_enviada=fila["cantidad_enviada"]
        )


def _agregar_equipos(despacho: Despacho, ordenes: list, autor, publicador, reloj) -> None:
    """HU07 CA4.1, CA4.3 y CA4.5: la etapa del equipo tiene que coincidir con el sentido."""
    for orden in ordenes:
        movida = aplicar_evento_de_despacho(
            orden,
            "despachar",
            autor,
            despacho_id=despacho.pk,
            comentario=_describir_viaje(despacho),
            publicador=publicador,
            reloj=reloj,
        )
        if movida.estado != ETAPA_AL_SALIR[despacho.sentido]:
            mensaje = MENSAJE_EQUIPO_EN_OTRA_ETAPA.format(codigo=movida.codigo)
            raise TransicionNoPermitida(mensaje)
        DespachoDetalle.objects.create(despacho=despacho, orden_mantenimiento=movida)


def _describir_viaje(despacho: Despacho) -> str:
    """'DES-2026-00084 · AHK712'."""
    return f"{despacho.codigo} · {despacho.vehiculo.placa}"


def registrar_despacho(
    viaje: dict,
    autor,
    *,
    publicador: PublicadorEventos = publicador_global,
    reloj: Reloj = reloj_del_sistema,
) -> Despacho:
    """HU05 CA2.1 a CA2.7. `viaje`: sentido, vehiculo, chofer (opcional), fecha_hora_salida,
    numero_bultos, observacion, motivo_sin_carga, items [{pedido_item_id, cantidad_enviada}] y
    equipos [orden]. Todo o nada: si una línea falla, no queda despacho."""
    sentido = viaje["sentido"]
    items = viaje.get("items") or []
    equipos = viaje.get("equipos") or []
    exigir_sentido_permitido(sentido, autor)
    motivo_sin_carga = validar_carga(sentido, items, equipos, viaje.get("motivo_sin_carga"))
    momento = reloj.ahora()
    with transaction.atomic():
        despacho = _crear_despacho(viaje, motivo_sin_carga, autor, momento)
        _agregar_items(despacho, items, autor, momento)
        _agregar_equipos(despacho, equipos, autor, publicador, reloj)
        publicador.publicar(
            evento_de_despacho(
                "DespachoRegistrado",
                Accion.CREAR,
                despacho,
                autor,
                hechos={"cantidad_de_items": len(items), "cantidad_de_equipos": len(equipos)},
                valores_nuevos={
                    "sentido": sentido,
                    "vehiculo": despacho.vehiculo.placa,
                    "conductor": despacho.chofer.nombre_completo,
                    "items": len(items),
                    "equipos": len(equipos),
                },
            )
        )
    return despacho
