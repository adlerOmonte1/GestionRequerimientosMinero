"""Dividir una línea en dos · HU04 CA4.1 · CU-04.4.

RN06 (atención parcial) y, desde el módulo 8, RN23 (despacho) y RN24 (recepción). La línea
original se queda con una parte y nace otra, ligada a ella, con el saldo."""

from decimal import Decimal

from apps.pedidos.models import PedidoItem

from .historial import registrar_cambio_de_item

# Lo que la línea nueva copia de la original; la decisión de atención no se hereda.
CAMPOS_QUE_HEREDA = (
    "pedido",
    "descripcion",
    "unidad_medida",
    "categoria_item",
    "item_catalogo",
    "finalidad_uso",
    "foto",
    "marca_preferida",
    "medida_especificacion",
    "equipo_destino",
    "reemplaza_malogrado",
    "perecible",
    "observacion",
    "estado",
)


def dividir_item(
    item: PedidoItem, cantidad_que_se_queda: Decimal, tipo_origen: str, autor
) -> PedidoItem:
    """HU04 CA4.1. Con 10 unidades, si se queda con 6, la original pasa a 6 y nace otra de 4.

    Guarda las dos líneas; se llama dentro de la transacción del caso de uso.
    """
    heredado = {campo: getattr(item, campo) for campo in CAMPOS_QUE_HEREDA}
    saldo = PedidoItem.objects.create(
        **heredado,
        cantidad=item.cantidad - cantidad_que_se_queda,
        item_origen=item,
        tipo_origen=tipo_origen,
        usuario_registro=autor,
    )
    item.cantidad = cantidad_que_se_queda
    item.save(update_fields=["cantidad"])
    registrar_cambio_de_item(saldo, None, "dividir", autor, "Saldo de una línea dividida")
    return saldo
