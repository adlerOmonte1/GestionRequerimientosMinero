"""Líneas que nacen de otra · HU04 CA4.1 (RN06), HU05 CA2.3 (RN23), HU06 CA1.3 (RN24) y CA3.1
(RN12). Al dividir, la línea original se queda con una parte y nace otra, ligada a ella, con el
saldo. La reposición es una línea nueva, ligada a la que llegó observada."""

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
# Al dividir por el transporte, lo decidido sigue valiendo para las dos partes: el saldo del
# almacén es el mismo sustituto y la misma compra que lo enviado.
CAMPOS_DE_LA_DECISION = ("descripcion_reemplazo", "fecha_hora_compra", "proveedor")


def dividir_item(
    item: PedidoItem, cantidad_que_se_queda: Decimal, tipo_origen: str, autor, momento=None
) -> PedidoItem:
    """HU04 CA4.1. Con 10 unidades, si se queda con 6, la original pasa a 6 y nace otra de 4.

    Guarda las dos líneas; se llama dentro de la transacción del caso de uso. `momento` marca el
    saldo con la misma hora que el despacho que lo causó.
    """
    campos = CAMPOS_QUE_HEREDA
    if tipo_origen != "DIVISION_PARCIAL":
        campos = CAMPOS_QUE_HEREDA + CAMPOS_DE_LA_DECISION
    heredado = {campo: getattr(item, campo) for campo in campos}
    if momento is not None:
        heredado["fecha_registro"] = momento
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


def crear_reposicion(item: PedidoItem, observacion: str, autor) -> PedidoItem:
    """HU06 CA3.1 y CA3.2: pide de nuevo lo que llegó observado, en el mismo pedido y ligado a la
    línea original, con la observación que lo originó."""
    heredado = {campo: getattr(item, campo) for campo in CAMPOS_QUE_HEREDA}
    heredado["estado"] = PedidoItem.REGISTRADO
    heredado["observacion"] = observacion
    nuevo = PedidoItem.objects.create(
        **heredado,
        cantidad=item.cantidad,
        item_origen=item,
        tipo_origen="REPOSICION",
        usuario_registro=autor,
    )
    registrar_cambio_de_item(nuevo, None, "reponer", autor, f"Reposición: {observacion}")
    return nuevo
