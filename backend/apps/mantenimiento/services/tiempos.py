"""Cuánto tiempo lleva fuera de operación un equipo y en qué se fue · HU07 · CU-07.7 · RF39,
indicador I7.

Sale de la línea de tiempo: cada entrada abre una etapa que dura hasta la siguiente; la última,
hasta que se cierra la orden o hasta ahora (CA7.1 y CA7.2)."""

from datetime import datetime, timedelta

# El estado en que estaba el equipo: la etapa que se mide, en el orden del recorrido (W24).
ETAPA_POR_ESTADO = {
    "REPORTADO": "ESPERA_EN_MINA",
    "EN_TRASLADO_A_OFICINA": "TRASLADO_A_OFICINA",
    "EN_OFICINA": "ESPERA_EN_OFICINA",
    "EN_TALLER": "TALLER",
    "EN_ALMACEN": "ALMACEN",
    "EN_TRASLADO_A_MINA": "TRASLADO_A_MINA",
}


def calcular_tiempo_fuera_de_operacion(orden, ahora: datetime) -> timedelta:
    """HU07 CA7.1 y CA7.2: desde el reporte hasta el cierre, o hasta ahora si sigue abierta."""
    fin = orden.fecha_cierre or ahora
    return fin - orden.fecha_reporte


def _sumar_por_estado(orden, ahora: datetime) -> dict:
    """CA7.1: {'REPORTADO': 3 h, 'EN_OFICINA': 1 d}. Solo los estados recorridos; uno visitado dos
    veces (un despacho anulado) suma las dos."""
    entradas = list(orden.historial.all())
    fin_de_la_ultima = orden.fecha_cierre or ahora
    duraciones = {}
    for posicion, entrada in enumerate(entradas):
        if entrada.estado_nuevo not in ETAPA_POR_ESTADO:
            continue
        if posicion + 1 < len(entradas):
            fin = entradas[posicion + 1].fecha_hora
        else:
            fin = fin_de_la_ultima
        acumulado = duraciones.get(entrada.estado_nuevo, timedelta())
        duraciones[entrada.estado_nuevo] = acumulado + (fin - entrada.fecha_hora)
    return duraciones


def medir_tiempos_de_la_orden(orden, ahora: datetime) -> dict:
    """HU07 CA7.1 a CA7.3: el total y las seis etapas; la que no se recorrió queda sin tiempo
    (None), no en cero."""
    duraciones = _sumar_por_estado(orden, ahora)
    abierta = orden.fecha_cierre is None
    etapas = []
    for estado, etapa in ETAPA_POR_ESTADO.items():
        etapas.append(
            {
                "etapa": etapa,
                "duracion": duraciones.get(estado),
                "en_curso": abierta and orden.estado == estado,
            }
        )
    return {
        "total": calcular_tiempo_fuera_de_operacion(orden, ahora),
        "en_curso": abierta,
        "etapas": etapas,
    }
