"""La búsqueda de despachos como tabla de Excel (CU-10.3): las columnas de la W15."""

from common.excel import ENTERO, FECHA_HORA, Columna

COLUMNAS_DE_DESPACHOS = [
    Columna("codigo", "Código"),
    Columna("sentido", "Sentido"),
    Columna("estado", "Estado"),
    Columna("placa", "Placa"),
    Columna("conductor", "Conductor"),
    Columna("salida", "Salida", FECHA_HORA),
    Columna("llegada", "Llegada", FECHA_HORA),
    Columna("bultos", "Bultos", ENTERO),
    Columna("carga", "Carga"),
]


def _nombrar_carga(linea) -> str:
    if linea.pedido_item is not None:
        return linea.pedido_item.descripcion
    return linea.orden_mantenimiento.equipo.nombre_visible


def escribir_fila_de_despacho(despacho) -> dict:
    carga = [_nombrar_carga(linea) for linea in despacho.detalles.all()]
    return {
        "codigo": despacho.codigo,
        "sentido": despacho.get_sentido_display(),
        "estado": despacho.get_estado_display(),
        "placa": despacho.vehiculo.placa,
        "conductor": despacho.chofer.nombre_completo,
        "salida": despacho.fecha_hora_salida,
        "llegada": despacho.fecha_hora_llegada,
        "bultos": despacho.numero_bultos,
        "carga": ", ".join(carga),
    }
