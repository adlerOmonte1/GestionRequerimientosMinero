"""Validaciones de los pedidos, con los mensajes de sus criterios · HU02 · CU-02.1 y CU-02.6.

Se hacen en el servicio, aunque el formulario ya las haya hecho."""

from decimal import Decimal

from common.excepciones import ConflictoVersion, ValidacionNegocio

from .fotos import validar_foto

TRES_DECIMALES = Decimal("0.001")

MENSAJE_SIN_ITEMS = "Agregue al menos un ítem al pedido."
MENSAJE_DESCRIPCION = "Escriba qué necesita."
MENSAJE_UNIDAD = "Elija la unidad de medida."
MENSAJE_CANTIDAD = "La cantidad debe ser mayor que cero."
MENSAJE_MOTIVO_URGENCIA = "Explique por qué es urgente."
MENSAJE_FECHA = "La fecha en que se necesita no puede ser anterior al día del pedido."
MENSAJE_MOTIVO_ANULACION = "Escriba el motivo de la anulación."
MENSAJE_CONFLICTO = "Otra persona cambió este registro: recargue para ver lo nuevo."


def limpiar_texto(texto: str | None) -> str | None:
    """HU02 CU-02.1. '  para  el cargador ' → 'para el cargador'; '' → None."""
    return " ".join((texto or "").split()) or None


def validar_descripcion(descripcion: str | None, campo: str) -> str:
    """CU-02.1 CA1.2."""
    limpia = limpiar_texto(descripcion)
    if limpia is None:
        raise ValidacionNegocio(MENSAJE_DESCRIPCION, campo=campo)
    return limpia


def validar_cantidad(cantidad: Decimal | None, campo: str) -> Decimal:
    """CU-02.1 CA1.2. CA1.2. Decimal('3') → Decimal('3.000'); vacía, cero o negativa se rechaza."""
    if cantidad is None or cantidad <= 0:
        raise ValidacionNegocio(MENSAJE_CANTIDAD, campo=campo)
    return cantidad.quantize(TRES_DECIMALES)


def validar_unidad(unidad_medida, campo: str):
    """CU-02.1 CA1.2."""
    if unidad_medida is None:
        raise ValidacionNegocio(MENSAJE_UNIDAD, campo=campo)
    return unidad_medida


def validar_item(item_nuevo: dict, posicion: int) -> dict:
    """CU-02.1 CA1.2. CA1.2. Devuelve el ítem limpio; el campo del error dice cuál es, como
    'items.0.cantidad'."""
    prefijo = f"items.{posicion}."
    foto = item_nuevo.get("foto")
    if foto is not None:
        validar_foto(foto, prefijo + "foto")
    return {
        "descripcion": validar_descripcion(item_nuevo.get("descripcion"), prefijo + "descripcion"),
        "cantidad": validar_cantidad(item_nuevo.get("cantidad"), prefijo + "cantidad"),
        "unidad_medida": validar_unidad(item_nuevo.get("unidad_medida"), prefijo + "unidad_medida"),
        "categoria_item": item_nuevo.get("categoria_item"),
        "finalidad_uso": limpiar_texto(item_nuevo.get("finalidad_uso")),
        "marca_preferida": limpiar_texto(item_nuevo.get("marca_preferida")),
        "medida_especificacion": limpiar_texto(item_nuevo.get("medida_especificacion")),
        "equipo_destino": limpiar_texto(item_nuevo.get("equipo_destino")),
        "reemplaza_malogrado": bool(item_nuevo.get("reemplaza_malogrado")),
        "perecible": bool(item_nuevo.get("perecible")),
        "observacion": limpiar_texto(item_nuevo.get("observacion")),
        "foto": foto,
    }


def validar_items(items_nuevos: list | None) -> list[dict]:
    """CU-02.1 CA1.2."""
    if not items_nuevos:
        raise ValidacionNegocio(MENSAJE_SIN_ITEMS, campo="items")
    items_limpios = []
    for posicion, item_nuevo in enumerate(items_nuevos):
        items_limpios.append(validar_item(item_nuevo, posicion))
    return items_limpios


def exigir_motivo_de_anulacion(motivo: str | None) -> str:
    """CU-02.6 CA6.1."""
    motivo_limpio = limpiar_texto(motivo)
    if motivo_limpio is None:
        raise ValidacionNegocio(MENSAJE_MOTIVO_ANULACION, campo="motivo")
    return motivo_limpio


def exigir_version(registro, version_vista: int) -> None:
    """HU02 CA5.1 y RN22. El registro cambió desde que se mostró: no se pisa el cambio de
    otro.
    """
    if registro.version != version_vista:
        raise ConflictoVersion(MENSAJE_CONFLICTO)
