"""Consultar las órdenes y dónde está cada equipo · HU07 · CU-07.8 · RF40."""

from apps.mantenimiento.repositories import OrdenRepositorio

from .tiempos import calcular_tiempo_fuera_de_operacion

# Dónde está el equipo según el estado de su orden abierta (CA8.1).
UBICACION_POR_ESTADO = {
    "REPORTADO": "UNIDAD_MINERA",
    "EN_TRASLADO_A_OFICINA": "EN_TRASLADO",
    "EN_OFICINA": "OFICINA",
    "EN_TALLER": "TALLER",
    "EN_ALMACEN": "ALMACEN",
    "EN_TRASLADO_A_MINA": "EN_TRASLADO",
}


def listar_ordenes():
    """HU07 CA1.4: abiertas primero; entre ellas, las que detienen la operación."""
    return OrdenRepositorio.todas()


def listar_ordenes_del_equipo(equipo):
    """HU07 CA8.3."""
    return OrdenRepositorio.del_equipo(equipo.pk)


def nombrar_responsable(orden) -> str | None:
    """HU07 CA8.1: quién tiene el equipo en su etapa actual: el responsable de la última entrada."""
    entradas = list(orden.historial.all())
    if not entradas:
        return None
    ultima = entradas[-1]
    if ultima.usuario_responsable is not None:
        return ultima.usuario_responsable.nombre_completo
    return ultima.responsable_tercero


def ubicar_equipos(ordenes, ahora) -> list[dict]:
    """HU07 CA8.1: una fila por cada orden abierta, con su ubicación, responsable y tiempo."""
    filas = []
    for orden in ordenes:
        if orden.estado not in UBICACION_POR_ESTADO:
            continue
        filas.append(
            {
                "orden": orden,
                "ubicacion": UBICACION_POR_ESTADO[orden.estado],
                "responsable": nombrar_responsable(orden),
                "fuera_de_operacion": calcular_tiempo_fuera_de_operacion(orden, ahora),
            }
        )
    return filas
