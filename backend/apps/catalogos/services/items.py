"""Catálogo de ítems que crece con el uso · HU01 · CU-01.5 · RF07, RF49.

Secuencia: docs/modulos/M01-acceso-usuarios-catalogos/diagramas/secuencia/CU-01.5-*

`incorporar_item` la llamará el registro del pedido (módulo 4) al enviarlo. Agregar, editar o
desactivar un ítem a mano lo hace el Administrador con las funciones de `catalogos.py`.
"""

from django.db import transaction

from apps.catalogos.models import ItemCatalogo
from apps.catalogos.repositories import ItemCatalogoRepositorio
from common.eventos import PublicadorEventos, publicador_global

from ._eventos import registrar_creacion
from .validadores import limpiar_nombre


def incorporar_item(
    descripcion: str,
    autor,
    *,
    unidad_medida=None,
    categoria_item=None,
    publicador: PublicadorEventos = publicador_global,
) -> tuple[ItemCatalogo, bool]:
    """CU-01.5 CA5.1 y CA5.2. La descripción que no existe se incorpora al catálogo; la que ya
    existe, escrita con otras mayúsculas, tildes o espacios, no se duplica. Devuelve
    (ítem, incorporado).

    Si ya existe y está activo, su unidad y su categoría sugeridas pasan a ser las de este uso.
    Uno desactivado por error (CA5.3) no se vuelve a crear ni se reactiva solo.
    """
    nombre = limpiar_nombre(descripcion)
    existente = ItemCatalogoRepositorio.obtener_por_nombre(nombre)
    if existente is not None:
        if existente.activo:
            existente.unidad_medida = unidad_medida or existente.unidad_medida
            existente.categoria_item = categoria_item or existente.categoria_item
            existente.save(update_fields=["unidad_medida", "categoria_item"])
        return existente, False

    with transaction.atomic():
        item = ItemCatalogo.objects.create(
            nombre=nombre,
            unidad_medida=unidad_medida,
            categoria_item=categoria_item,
            usuario_creacion=autor,
        )
        registrar_creacion(item, autor, {"nombre": nombre, "activo": True}, publicador)
    return item, True
