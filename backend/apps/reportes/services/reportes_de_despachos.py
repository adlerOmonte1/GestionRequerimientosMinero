"""Reportes de despachos · HU10 · CU-10.1: faltantes por despacho y despachos por vehículo."""

from apps.despachos.models import Despacho, DespachoDetalle
from apps.reportes.repositories import ReporteRepositorio
from common.excel import ENTERO, FECHA_HORA, PORCENTAJE, Columna

from .formulas import calcular_porcentaje
from .tabla import Reporte


def _contar_items_y_faltantes(despacho) -> tuple[int, int]:
    """(ítems que llevó, cuántos llegaron como faltante). Los equipos no cuentan."""
    items = 0
    faltantes = 0
    for linea in despacho.detalles.all():
        if linea.pedido_item_id is None:
            continue
        items += 1
        if linea.estado_recepcion == DespachoDetalle.FALTANTE:
            faltantes += 1
    return items, faltantes


def armar_faltantes_por_despacho(desde, hasta, ahora) -> Reporte:
    """CU-10.1 CA1.1. Los despachos que llevaron ítems, con su porcentaje de faltantes."""
    filas = []
    total_de_items = 0
    total_de_faltantes = 0
    for despacho in ReporteRepositorio.despachos_realizados(desde, hasta):
        items, faltantes = _contar_items_y_faltantes(despacho)
        if items == 0:
            continue
        total_de_items += items
        total_de_faltantes += faltantes
        filas.append(
            {
                "codigo": despacho.codigo,
                "sentido": despacho.get_sentido_display(),
                "salida": despacho.fecha_hora_salida,
                "items": items,
                "faltantes": faltantes,
                "porcentaje": calcular_porcentaje(faltantes, items),
            }
        )
    totales = {
        "codigo": "Total",
        "items": total_de_items,
        "faltantes": total_de_faltantes,
        "porcentaje": calcular_porcentaje(total_de_faltantes, total_de_items),
    }
    return Reporte(
        titulo="Faltantes por despacho",
        columnas=[
            Columna("codigo", "Despacho"),
            Columna("sentido", "Sentido"),
            Columna("salida", "Salida", FECHA_HORA),
            Columna("items", "Ítems", ENTERO),
            Columna("faltantes", "Faltantes", ENTERO),
            Columna("porcentaje", "% faltantes", PORCENTAJE),
        ],
        filas=filas,
        totales=totales if filas else None,
    )


def armar_despachos_por_vehiculo(desde, hasta, ahora) -> Reporte:
    """CU-10.1 CA1.1. Los viajes de cada placa, por sentido."""
    viajes = {}
    for despacho in ReporteRepositorio.despachos_realizados(desde, hasta):
        placa = despacho.vehiculo.placa
        fila = viajes.setdefault(
            placa, {"placa": placa, "hacia_mina": 0, "hacia_oficina": 0, "total": 0}
        )
        if despacho.sentido == Despacho.HACIA_MINA:
            fila["hacia_mina"] += 1
        else:
            fila["hacia_oficina"] += 1
        fila["total"] += 1
    filas = []
    totales = {"placa": "Total", "hacia_mina": 0, "hacia_oficina": 0, "total": 0}
    for placa in sorted(viajes):
        fila = viajes[placa]
        filas.append(fila)
        totales["hacia_mina"] += fila["hacia_mina"]
        totales["hacia_oficina"] += fila["hacia_oficina"]
        totales["total"] += fila["total"]
    return Reporte(
        titulo="Despachos por vehículo",
        columnas=[
            Columna("placa", "Placa"),
            Columna("hacia_mina", "Hacia la mina", ENTERO),
            Columna("hacia_oficina", "Hacia la oficina", ENTERO),
            Columna("total", "Total", ENTERO),
        ],
        filas=filas,
        totales=totales if filas else None,
    )
