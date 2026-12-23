"""Reportes de pedidos · HU10 · CU-10.1: por estado y tiempos de lectura y de atención."""

from apps.pedidos.models import Pedido
from apps.reportes.repositories import ReporteRepositorio
from common.excel import DURACION, ENTERO, FECHA_HORA, Columna

from .formulas import promediar_en_segundos
from .hitos import buscar_primera_lectura, buscar_primera_salida, medir_desde_el_envio
from .tabla import Reporte


def armar_pedidos_por_estado(desde, hasta, ahora) -> Reporte:
    """CU-10.1 CA1.1. Solo los estados que tienen pedidos, y el total."""
    cantidad_por_estado = {}
    total = 0
    for pedido in ReporteRepositorio.pedidos_enviados(desde, hasta):
        cantidad_por_estado[pedido.estado] = cantidad_por_estado.get(pedido.estado, 0) + 1
        total += 1
    filas = []
    for estado, nombre in Pedido.ESTADOS:
        if estado in cantidad_por_estado:
            filas.append({"estado": nombre, "pedidos": cantidad_por_estado[estado]})
    return Reporte(
        titulo="Pedidos por estado",
        columnas=[Columna("estado", "Estado"), Columna("pedidos", "Pedidos", ENTERO)],
        filas=filas,
        totales={"estado": "Total", "pedidos": total} if total else None,
    )


def _en_segundos(duracion) -> int | None:
    if duracion is None:
        return None
    return round(duracion.total_seconds())


def armar_tiempos_de_lectura_y_atencion(desde, hasta, ahora) -> Reporte:
    """CU-10.1 CA1.1. Un pedido por fila, con lo que tardó en leerse y en salir, y el promedio."""
    filas = []
    lecturas = []
    atenciones = []
    for pedido in ReporteRepositorio.pedidos_enviados(desde, hasta):
        primera_lectura = buscar_primera_lectura(pedido)
        primera_salida = buscar_primera_salida(pedido)
        lectura = medir_desde_el_envio(pedido, primera_lectura)
        atencion = medir_desde_el_envio(pedido, primera_salida)
        if lectura is not None:
            lecturas.append(lectura)
        if atencion is not None:
            atenciones.append(atencion)
        filas.append(
            {
                "codigo": pedido.codigo,
                "tipo": pedido.get_tipo_display(),
                "enviado": pedido.fecha_registro,
                "leido": primera_lectura,
                "despachado": primera_salida,
                "lectura": _en_segundos(lectura),
                "atencion": _en_segundos(atencion),
            }
        )
    totales = {
        "codigo": "Promedio",
        "lectura": promediar_en_segundos(lecturas),
        "atencion": promediar_en_segundos(atenciones),
    }
    return Reporte(
        titulo="Tiempos de lectura y de atención",
        columnas=[
            Columna("codigo", "Pedido"),
            Columna("tipo", "Tipo"),
            Columna("enviado", "Enviado", FECHA_HORA),
            Columna("leido", "Leído", FECHA_HORA),
            Columna("despachado", "Despachado", FECHA_HORA),
            Columna("lectura", "Lectura", DURACION),
            Columna("atencion", "Atención", DURACION),
        ],
        filas=filas,
        totales=totales if filas else None,
    )
