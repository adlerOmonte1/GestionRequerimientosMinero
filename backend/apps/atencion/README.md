# apps/atencion

| Campo | Valor |
|---|---|
| Módulo | [M03](../../../docs/modulos/M03-atencion-oficina/README.md) |
| Historias | HU03, HU04 |
| Puede importar de | common, pedidos (D08 §4.1) |
| Tablas | Las de sus historias en [diseno-por-historia.md](../../../docs/trazabilidad/diseno-por-historia.md) y [entidad-relacion.md](../../../docs/diagramas/entidad-relacion.md); se crean con la skill `modelos-desde-er` |

## Casos de uso

| Caso de uso | Nombre |
|---|---|
| [CU-03.1](../../../docs/modulos/M03-atencion-oficina/casos-de-uso/CU-03.1-ver-la-bandeja-de-pendientes-de-la-oficina.md) | Ver la bandeja de pendientes de la oficina |
| [CU-03.2](../../../docs/modulos/M03-atencion-oficina/casos-de-uso/CU-03.2-registrar-la-lectura-de-un-pedido.md) | Registrar la lectura de un pedido |
| [CU-04.1](../../../docs/modulos/M03-atencion-oficina/casos-de-uso/CU-04.1-decidir-la-atencion-de-cada-item.md) | Decidir la atención de cada ítem |
| [CU-04.2](../../../docs/modulos/M03-atencion-oficina/casos-de-uso/CU-04.2-asignar-y-reasignar-responsables.md) | Asignar y reasignar responsables |
| [CU-04.3](../../../docs/modulos/M03-atencion-oficina/casos-de-uso/CU-04.3-marcar-un-item-como-comprado.md) | Marcar un ítem como comprado |
| [CU-04.4](../../../docs/modulos/M03-atencion-oficina/casos-de-uso/CU-04.4-atender-parcialmente-un-item.md) | Atender parcialmente un ítem |
| [CU-04.5](../../../docs/modulos/M03-atencion-oficina/casos-de-uso/CU-04.5-marcar-un-item-como-no-enviado-y-reevaluarlo.md) | Marcar un ítem como no enviado y reevaluarlo |
| [CU-04.6](../../../docs/modulos/M03-atencion-oficina/casos-de-uso/CU-04.6-postergar-un-item.md) | Postergar un ítem |
| [CU-04.7](../../../docs/modulos/M03-atencion-oficina/casos-de-uso/CU-04.7-registrar-el-monto-de-lo-comprado.md) | ~~Registrar el monto de lo comprado~~ Retirado (17/12/2026) |
| [CU-04.8](../../../docs/modulos/M03-atencion-oficina/casos-de-uso/CU-04.8-conocer-el-estado-calculado-del-pedido.md) | Conocer el estado calculado del pedido |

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

## Tareas programadas

- `reactivar_postergados` en `management/commands/` (cron, ADR-11, `docs/arquitectura/infraestructura/entorno-desarrollo.md`).
