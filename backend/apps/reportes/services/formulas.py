"""Las dos cuentas de los indicadores del D02: promedio de tiempos y porcentaje · HU10 · CU-10.2.

Sin datos devuelven `None`, que la pantalla muestra como «sin datos» y nunca como cero (CA2.2)."""

from datetime import timedelta


def promediar_en_segundos(duraciones: list[timedelta]) -> int | None:
    """CU-10.2 CA2.2. [30 min, 10 min] → 1200; [] → None."""
    if not duraciones:
        return None
    total = sum(duraciones, timedelta())
    return round(total.total_seconds() / len(duraciones))


def calcular_porcentaje(parte: int, total: int) -> float | None:
    """CU-10.2 CA2.2. (1, 3) → 33.3; (0, 0) → None."""
    if total == 0:
        return None
    return round(parte * 100 / total, 1)
