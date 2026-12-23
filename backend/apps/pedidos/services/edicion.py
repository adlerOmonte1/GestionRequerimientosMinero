"""Corregir y agregar ítems · HU02 · CU-02.5 · RF10, RN22.

Secuencia: docs/modulos/M02-registro-pedidos/diagramas/secuencia/CU-02.5-*
"""

from decimal import Decimal

from django.db import transaction

from apps.pedidos.models import Pedido, PedidoItem
from apps.pedidos.repositories import ItemRepositorio, PedidoRepositorio
from common.eventos import Accion, PublicadorEventos, diferencias, publicador_global
from common.excepciones import TransicionNoPermitida
from common.reloj import Reloj, reloj_del_sistema
from common.validadores import exigir_version, limpiar_texto

from ._items import crear_item
from .estado_pedido import recalcular_estado_del_pedido
from .eventos import evento_de_item, valores_del_item
from .fotos import validar_foto
from .historial import registrar_cambio_de_item
from .validadores import (
    validar_cantidad,
    validar_descripcion,
    validar_items,
    validar_unidad,
)

MENSAJE_YA_LEIDO = "La oficina ya leyó o atendió este ítem: agregue un ítem nuevo o anule este."
MENSAJE_PEDIDO_CERRADO = "El pedido está cerrado o anulado: registre un pedido nuevo."

CAMPOS_DE_TEXTO = (
    "finalidad_uso",
    "marca_preferida",
    "medida_especificacion",
    "equipo_destino",
    "observacion",
)

# Cómo se nombra cada campo en la línea de tiempo del pedido.
ETIQUETAS_DEL_HISTORIAL = {
    "nombre": "descripción",
    "finalidad_uso": "para qué se usa",
    "marca_preferida": "marca",
    "medida_especificacion": "medida",
    "equipo_destino": "equipo de destino",
    "reemplaza_malogrado": "reemplaza uno malogrado",
    "observacion": "observación",
}


def _validar_cambios(cambios: dict) -> dict:
    """Solo los campos enviados, con las mismas reglas que al registrar (CA1.2)."""
    limpios = {}
    if "descripcion" in cambios:
        limpios["descripcion"] = validar_descripcion(cambios["descripcion"], "descripcion")
    if "cantidad" in cambios:
        limpios["cantidad"] = validar_cantidad(cambios["cantidad"], "cantidad")
    if "unidad_medida" in cambios:
        limpios["unidad_medida"] = validar_unidad(cambios["unidad_medida"], "unidad_medida")
    for campo in CAMPOS_DE_TEXTO:
        if campo in cambios:
            limpios[campo] = limpiar_texto(cambios[campo])
    for campo in ("reemplaza_malogrado", "perecible"):
        if campo in cambios:
            limpios[campo] = bool(cambios[campo])
    if cambios.get("foto") is not None:
        validar_foto(cambios["foto"], "foto")
        limpios["foto"] = cambios["foto"]
    return limpios


def _escribir_contenido(campo: str, contenido) -> str:
    """'4.000' → '4', True → 'sí', None → 'vacío'."""
    if contenido is None:
        return "vacío"
    if isinstance(contenido, bool):
        return "sí" if contenido else "no"
    if campo == "cantidad":
        return f"{Decimal(contenido).normalize():f}"
    return str(contenido)


def _escribir_antes(valores_anteriores: dict) -> str:
    """{'cantidad': '2.500'} → 'Antes: cantidad 2.5' (CA5.1: el historial guarda lo anterior)."""
    partes = []
    for campo, contenido in valores_anteriores.items():
        etiqueta = ETIQUETAS_DEL_HISTORIAL.get(campo, campo)
        partes.append(f"{etiqueta} {_escribir_contenido(campo, contenido)}")
    return "Antes: " + ", ".join(partes)


def editar_item(
    item: PedidoItem,
    cambios: dict,
    autor,
    *,
    version: int,
    publicador: PublicadorEventos = publicador_global,
    reloj: Reloj = reloj_del_sistema,
) -> PedidoItem:
    """CU-02.5 CA5.1 y CA5.2: solo mientras nadie lo haya leído y esté REGISTRADO."""
    limpios = _validar_cambios(cambios)
    with transaction.atomic():
        pedido = PedidoRepositorio.bloquear(item.pedido_id)
        item = ItemRepositorio.bloquear(item.pk)
        exigir_version(item, version)
        if PedidoRepositorio.fue_leido(pedido) or item.estado != PedidoItem.REGISTRADO:
            raise TransicionNoPermitida(MENSAJE_YA_LEIDO)
        antes = valores_del_item(item)
        foto_nueva = "foto" in limpios
        for campo, contenido in limpios.items():
            setattr(item, campo, contenido)
        anteriores, nuevos = diferencias(antes, valores_del_item(item))
        if not nuevos and not foto_nueva:
            return item
        item.version += 1
        item.save()
        registrar_cambio_de_item(
            item, item.estado, "editar", autor, _escribir_antes(anteriores) if anteriores else None
        )
        item.pedido = pedido
        publicador.publicar(
            evento_de_item(
                "ItemEditado",
                Accion.MODIFICAR,
                item,
                autor,
                valores_anteriores=anteriores,
                valores_nuevos=nuevos,
            )
        )
    return item


def agregar_items(
    pedido: Pedido,
    items_nuevos: list,
    autor,
    *,
    publicador: PublicadorEventos = publicador_global,
    reloj: Reloj = reloj_del_sistema,
) -> list[PedidoItem]:
    """CU-02.5 CA5.3 y CA5.4: mientras el pedido no esté cerrado ni anulado."""
    items = validar_items(items_nuevos)
    with transaction.atomic():
        pedido = PedidoRepositorio.bloquear(pedido.pk)
        if pedido.estado in (Pedido.CERRADO, Pedido.ANULADO):
            raise TransicionNoPermitida(MENSAJE_PEDIDO_CERRADO)
        agregados = []
        for posicion, item_limpio in enumerate(items):
            item = crear_item(pedido, item_limpio, autor, publicador, "agregar")
            es_el_primero = posicion == 0  # un solo aviso por tanda (HU08 CA1.1)
            publicador.publicar(
                evento_de_item(
                    "ItemAgregado",
                    Accion.CREAR,
                    item,
                    autor,
                    hechos={"items_agregados": len(items)} if es_el_primero else None,
                    valores_nuevos=valores_del_item(item),
                )
            )
            agregados.append(item)
        recalcular_estado_del_pedido(pedido, autor, reloj.ahora())
    return agregados
