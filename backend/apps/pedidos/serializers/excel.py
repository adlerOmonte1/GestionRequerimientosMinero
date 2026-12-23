"""La búsqueda de pedidos como tabla de Excel (CU-10.3): las columnas de la W07."""

from common.excel import ENTERO, FECHA, FECHA_HORA, Columna

COLUMNAS_DE_PEDIDOS = [
    Columna("codigo", "Código"),
    Columna("tipo", "Tipo"),
    Columna("estado", "Estado"),
    Columna("solicitante", "Solicitante"),
    Columna("enviado", "Enviado", FECHA_HORA),
    Columna("fecha_necesaria", "Se necesita", FECHA),
    Columna("cantidad_items", "Ítems", ENTERO),
    Columna("detalle", "Detalle"),
]


def escribir_fila_de_pedido(pedido) -> dict:
    descripciones = [item.descripcion for item in pedido.items.all()]
    return {
        "codigo": pedido.codigo,
        "tipo": pedido.get_tipo_display(),
        "estado": pedido.get_estado_display(),
        "solicitante": pedido.usuario_solicitante.nombre_completo,
        "enviado": pedido.fecha_registro,
        "fecha_necesaria": pedido.fecha_necesaria,
        "cantidad_items": len(descripciones),
        "detalle": ", ".join(descripciones),
    }
