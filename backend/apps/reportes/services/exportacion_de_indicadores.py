"""Los indicadores como tabla de Excel (CU-10.3): tiempos en horas y porcentajes en números."""

from common.excel import DURACION, ENTERO, PORCENTAJE, Columna

from .indicadores import UNIDAD_DURACION

NOMBRES_DE_INDICADOR = {
    "I1": "Tiempo de lectura del pedido",
    "I2": "Tiempo de atención del pedido",
    "I3": "Pedidos con decisión oportuna",
    "I4": "Ítems recibidos conformes",
    "I5": "Faltantes por despacho",
    "I6": "Despachos con recepción confirmada",
    "I7": "Tiempo de los equipos en mantenimiento",
}
COLUMNAS_DE_INDICADORES = [
    Columna("codigo", "Código"),
    Columna("indicador", "Indicador"),
    Columna("tiempo", "Tiempo promedio", DURACION),
    Columna("porcentaje", "Porcentaje", PORCENTAJE),
    Columna("numerador", "Casos", ENTERO),
    Columna("denominador", "De un total de", ENTERO),
]


def escribir_filas_de_indicadores(indicadores: list[dict]) -> list[dict]:
    """CU-10.3 CA3.2. El resultado va en la columna de su unidad, para que las dos queden como
    números."""
    filas = []
    for indicador in indicadores:
        es_tiempo = indicador["unidad"] == UNIDAD_DURACION
        filas.append(
            {
                "codigo": indicador["codigo"],
                "indicador": NOMBRES_DE_INDICADOR[indicador["codigo"]],
                "tiempo": indicador["valor"] if es_tiempo else None,
                "porcentaje": None if es_tiempo else indicador["valor"],
                "numerador": indicador["numerador"],
                "denominador": indicador["denominador"],
            }
        )
    return filas
