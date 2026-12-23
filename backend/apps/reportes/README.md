# apps/reportes

| Campo | Valor |
|---|---|
| Módulo | [M09](../../../docs/modulos/M09-reportes/README.md) |
| Historias | HU10 |
| Puede importar de | common, pedidos, despachos, mantenimiento (D08 §4.1) |
| Tablas | Ninguna propia: lee las de pedidos, despachos y mantenimiento |

## Casos de uso

| Caso de uso | Nombre | Ruta |
|---|---|---|
| [CU-10.1](../../../docs/modulos/M09-reportes/casos-de-uso/CU-10.1-emitir-reportes-de-gestion.md) | Emitir reportes de gestión | `GET /reportes/{tipo}/` |
| [CU-10.2](../../../docs/modulos/M09-reportes/casos-de-uso/CU-10.2-calcular-los-indicadores-de-seguimiento.md) | Calcular los indicadores de seguimiento | `GET /reportes/indicadores/` |
| [CU-10.3](../../../docs/modulos/M09-reportes/casos-de-uso/CU-10.3-exportar-a-excel.md) | Exportar a Excel | las anteriores y los listados, con `formato=xlsx` |

El Excel y la exportación de listados están en `common/excel.py` y `common/exportacion.py`, porque
las demás apps no pueden importar `reportes`. La búsqueda del CU-09.3 son los filtros de los
listados de `pedidos`, `despachos` y `mantenimiento`; sus pruebas están aquí, juntas.

## Capas

```text
repositories/  lo del periodo: pedidos enviados, despachos realizados, órdenes reportadas
services/      indicadores.py (fórmulas del D02), hitos.py, reportes.py (un archivo por tema)
serializers/   el periodo que llega y las tablas que salen
views/         dos vistas de solo lectura
tests/         una prueba por criterio, con un periodo de resultados conocidos (conftest.py)
```
