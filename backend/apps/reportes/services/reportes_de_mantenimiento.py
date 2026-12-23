"""Reporte de tiempos de mantenimiento · HU10 · CU-10.1: cada orden con sus etapas."""

from apps.mantenimiento.models import OrdenMantenimiento
from apps.mantenimiento.services.tiempos import ETAPA_POR_ESTADO, medir_tiempos_de_la_orden
from apps.reportes.repositories import ReporteRepositorio
from common.excel import DURACION, FECHA_HORA, Columna

from .formulas import promediar_en_segundos
from .tabla import Reporte

TITULO_POR_ETAPA = {
    "ESPERA_EN_MINA": "Espera en la unidad minera",
    "TRASLADO_A_OFICINA": "Traslado a la oficina",
    "ESPERA_EN_OFICINA": "Espera en la oficina",
    "TALLER": "Taller",
    "ALMACEN": "Almacén",
    "TRASLADO_A_MINA": "Traslado a la unidad minera",
}
CLAVE_DEL_TOTAL = "total"


def _columnas() -> list[Columna]:
    columnas = [
        Columna("codigo", "Orden"),
        Columna("equipo", "Equipo"),
        Columna("reportada", "Reportada", FECHA_HORA),
        Columna("cerrada", "Cerrada", FECHA_HORA),
    ]
    for etapa in ETAPA_POR_ESTADO.values():
        columnas.append(Columna(etapa, TITULO_POR_ETAPA[etapa], DURACION))
    columnas.append(Columna(CLAVE_DEL_TOTAL, "Total", DURACION))
    return columnas


def _armar_fila(orden, medicion: dict) -> dict:
    fila = {
        "codigo": orden.codigo,
        "equipo": orden.equipo.nombre_visible,
        "reportada": orden.fecha_reporte,
        "cerrada": orden.fecha_cierre,
        CLAVE_DEL_TOTAL: round(medicion["total"].total_seconds()),
    }
    for tiempo in medicion["etapas"]:
        duracion = tiempo["duracion"]
        fila[tiempo["etapa"]] = None if duracion is None else round(duracion.total_seconds())
    return fila


def _promediar_las_cerradas(mediciones: list[dict]) -> dict:
    """El promedio de cada etapa y del total, con las órdenes que volvieron a operar (I7)."""
    totales = {"codigo": "Promedio de las cerradas"}
    duraciones_totales = []
    for medicion in mediciones:
        duraciones_totales.append(medicion["total"])
    totales[CLAVE_DEL_TOTAL] = promediar_en_segundos(duraciones_totales)
    for etapa in ETAPA_POR_ESTADO.values():
        duraciones = []
        for medicion in mediciones:
            for tiempo in medicion["etapas"]:
                if tiempo["etapa"] == etapa and tiempo["duracion"] is not None:
                    duraciones.append(tiempo["duracion"])
        totales[etapa] = promediar_en_segundos(duraciones)
    return totales


def armar_tiempos_de_mantenimiento(desde, hasta, ahora) -> Reporte:
    """CU-10.1 CA1.1. Las órdenes reportadas en el periodo; las abiertas cuentan hasta ahora."""
    filas = []
    cerradas = []
    for orden in ReporteRepositorio.ordenes_reportadas(desde, hasta):
        medicion = medir_tiempos_de_la_orden(orden, ahora)
        filas.append(_armar_fila(orden, medicion))
        if orden.estado == OrdenMantenimiento.EN_OPERACION:
            cerradas.append(medicion)
    return Reporte(
        titulo="Tiempos de mantenimiento",
        columnas=_columnas(),
        filas=filas,
        totales=_promediar_las_cerradas(cerradas) if filas else None,
    )
