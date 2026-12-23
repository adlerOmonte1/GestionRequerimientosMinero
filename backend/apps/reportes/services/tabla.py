"""Lo que devuelve todo reporte · HU10 · CU-10.1.

Columnas, filas y totales; sin datos, sin totales (CA1.2)."""

from dataclasses import dataclass

from common.excel import Columna


@dataclass(frozen=True)
class Reporte:
    titulo: str
    columnas: list[Columna]
    filas: list[dict]
    totales: dict | None
