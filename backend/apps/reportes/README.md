# apps/reportes

| Campo | Valor |
|---|---|
| Módulo | [M09](../../../docs/modulos/M09-reportes/README.md) |
| Historias | HU10 |
| Puede importar de | common, pedidos, despachos, mantenimiento (D08 §4.1) |
| Tablas | Las de sus historias en [diseno-por-historia.md](../../../docs/trazabilidad/diseno-por-historia.md) y [entidad-relacion.md](../../../docs/diagramas/entidad-relacion.md); se crean con la skill `modelos-desde-er` |

## Casos de uso

| Caso de uso | Nombre |
|---|---|
| [CU-10.1](../../../docs/modulos/M09-reportes/casos-de-uso/CU-10.1-emitir-reportes-de-gestion.md) | Emitir reportes de gestión |
| [CU-10.2](../../../docs/modulos/M09-reportes/casos-de-uso/CU-10.2-calcular-los-indicadores-de-seguimiento.md) | Calcular los indicadores de seguimiento |
| [CU-10.3](../../../docs/modulos/M09-reportes/casos-de-uso/CU-10.3-exportar-a-excel.md) | Exportar a Excel |

Cada uno tiene su diagrama de secuencia en `docs/modulos/<módulo>/diagramas/secuencia/`.

## Capas

```text
models/        tablas del D07 (un archivo por agregado)
repositories/  consultas y bloqueo con version
reglas/        reglas, estados y estrategias, sin HTTP ni ORM
services/      casos de uso: funciones agrupadas por tema (ADR-19)
serializers/   formato JSON
views/         ViewSets: entrada y salida HTTP
tests/         una prueba por criterio de aceptación
```

`views → services → reglas / repositories → models`. Reglas de escritura: skills `codigo-legible` y `solid-buenas-practicas-backend`.
