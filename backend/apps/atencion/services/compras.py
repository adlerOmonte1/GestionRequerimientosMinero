"""Responsables y compra · HU04 · CU-04.2 y CU-04.3 · RF17, RF18.

Secuencia: docs/modulos/M03-atencion-oficina/diagramas/secuencia/CU-04.2-* y CU-04.3-*
"""

from django.db import transaction

from apps.atencion.repositories import AsignacionRepositorio
from apps.pedidos.models import PedidoItem
from apps.pedidos.services.estados import ESTADOS_CON_RESPONSABLES
from apps.pedidos.services.eventos import evento_de_item
from common.eventos import Accion, PublicadorEventos, publicador_global
from common.excepciones import TransicionNoPermitida
from common.reloj import Reloj, reloj_del_sistema
from common.validadores import limpiar_texto

from .cambios import aplicar_transicion, bloquear_item, guardar_item
from .responsables import dejar_como_responsables, escribir_nombres
from .validadores import validar_fecha_de_compra, validar_responsables

MENSAJE_SIN_RESPONSABLES_EN_ESE_ESTADO = "Solo un ítem por comprar o en almacén tiene responsables."


def _listar_ids_de_los_nuevos(responsables: list, anteriores: list) -> list[int]:
    """HU08 CA1.2: solo se avisa a quien no estaba. Antes Luis; ahora Luis y Fran → [id de Fran]."""
    return [usuario.pk for usuario in responsables if usuario not in anteriores]


def asignar_responsables(
    item: PedidoItem,
    responsables: list,
    autor,
    *,
    version: int,
    publicador: PublicadorEventos = publicador_global,
    reloj: Reloj = reloj_del_sistema,
) -> PedidoItem:
    """CU-04.2 CA2.1 a CA2.4. La lista reemplaza a la anterior: no puede quedar vacía."""
    responsables = validar_responsables(responsables)
    with transaction.atomic():
        item = bloquear_item(item, version)
        if item.estado not in ESTADOS_CON_RESPONSABLES:
            raise TransicionNoPermitida(MENSAJE_SIN_RESPONSABLES_EN_ESE_ESTADO)
        anteriores = [
            fila.usuario_asignado for fila in AsignacionRepositorio.vigentes_del_item(item)
        ]
        if set(anteriores) == set(responsables):
            return item
        dejar_como_responsables(item, responsables, autor, reloj.ahora())
        guardar_item(item, autor, reloj.ahora())
        publicador.publicar(
            evento_de_item(
                "ResponsableAsignado",
                Accion.MODIFICAR,
                item,
                autor,
                hechos={"responsables_ids": _listar_ids_de_los_nuevos(responsables, anteriores)},
                valores_anteriores={"responsables": escribir_nombres(anteriores) or None},
                valores_nuevos={
                    "nombre": item.descripcion,
                    "responsables": escribir_nombres(responsables),
                },
            )
        )
    return item


def marcar_comprado(
    item: PedidoItem,
    compra: dict,
    autor,
    *,
    version: int,
    publicador: PublicadorEventos = publicador_global,
    reloj: Reloj = reloj_del_sistema,
) -> PedidoItem:
    """CU-04.3 CA3.1 a CA3.3. `compra`: fecha_hora_compra y proveedor, ambos opcionales."""
    momento = reloj.ahora()
    fecha_de_compra = validar_fecha_de_compra(compra.get("fecha_hora_compra"), momento)
    proveedor = limpiar_texto(compra.get("proveedor"))
    with transaction.atomic():
        item = bloquear_item(item, version)
        estado_anterior = item.estado
        comentario = f"Proveedor: {proveedor}" if proveedor else None
        aplicar_transicion(item, "marcar_comprado", autor, comentario)
        item.fecha_hora_compra = fecha_de_compra
        item.proveedor = proveedor
        guardar_item(item, autor, momento)
        publicador.publicar(
            evento_de_item(
                "ItemComprado",
                Accion.CAMBIAR_ESTADO,
                item,
                autor,
                valores_anteriores={"estado": estado_anterior},
                valores_nuevos={
                    "nombre": item.descripcion,
                    "estado": item.estado,
                    "fecha_hora_compra": fecha_de_compra.isoformat(),
                    "proveedor": proveedor,
                },
            )
        )
    return item
