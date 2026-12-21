# apps/auditoria

| Campo | Valor |
|---|---|
| Módulo | [M08](../../../docs/modulos/M08-auditoria-historial/README.md) |
| Historias | HU09 |
| Puede importar de | solo common: se suscribe a eventos, nadie la importa (D08 §4.1) |
| Tablas | Las de sus historias en [diseno-por-historia.md](../../../docs/trazabilidad/diseno-por-historia.md) y [entidad-relacion.md](../../../docs/diagramas/entidad-relacion.md); se crean con la skill `modelos-desde-er` |

## Casos de uso

| Caso de uso | Nombre |
|---|---|
| [CU-09.1](../../../docs/modulos/M08-auditoria-historial/casos-de-uso/CU-09.1-auditar-cada-operacion.md) | Auditar cada operación |
| [CU-09.2](../../../docs/modulos/M08-auditoria-historial/casos-de-uso/CU-09.2-ver-la-linea-de-tiempo-de-pedidos-items-y-ordenes.md) | Ver la línea de tiempo de pedidos, ítems y órdenes |
| [CU-09.3](../../../docs/modulos/M08-auditoria-historial/casos-de-uso/CU-09.3-buscar-y-filtrar-pedidos-despachos-y-ordenes.md) | Buscar y filtrar pedidos, despachos y órdenes |
| [CU-09.4](../../../docs/modulos/M08-auditoria-historial/casos-de-uso/CU-09.4-consultar-la-auditoria.md) | Consultar la auditoría |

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
