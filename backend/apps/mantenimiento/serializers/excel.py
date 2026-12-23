"""La búsqueda de órdenes como tabla de Excel (CU-10.3): las columnas de la W22."""

from common.excel import FECHA_HORA, Columna

COLUMNAS_DE_ORDENES = [
    Columna("codigo", "Código"),
    Columna("equipo", "Equipo"),
    Columna("estado", "Estado"),
    Columna("falla", "Falla observada"),
    Columna("reportada_por", "Reportada por"),
    Columna("reportada", "Reportada", FECHA_HORA),
    Columna("cerrada", "Cerrada", FECHA_HORA),
]


def escribir_fila_de_orden(orden) -> dict:
    return {
        "codigo": orden.codigo,
        "equipo": orden.equipo.nombre_visible,
        "estado": orden.get_estado_display(),
        "falla": orden.falla_observada,
        "reportada_por": orden.usuario_reporta.nombre_completo,
        "reportada": orden.fecha_reporte,
        "cerrada": orden.fecha_cierre,
    }
