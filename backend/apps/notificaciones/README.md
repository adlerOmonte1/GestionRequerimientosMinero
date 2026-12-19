# apps/notificaciones

| Campo | Valor |
|---|---|
| Módulo | [M07](../../../docs/modulos/M07-notificaciones-alertas/README.md) |
| Historias | HU08 |
| Puede importar de | solo common: se suscribe a eventos, nadie la importa (D08 §4.1) |
| Tablas | Las de sus historias en [diseno-por-historia.md](../../../docs/trazabilidad/diseno-por-historia.md) y [entidad-relacion.md](../../../docs/diagramas/entidad-relacion.md); se crean con la skill `modelos-desde-er` |

## Casos de uso

| Caso de uso | Nombre |
|---|---|
| [CU-08.1](../../../docs/modulos/M07-notificaciones-alertas/casos-de-uso/CU-08.1-recibir-notificaciones-push.md) | Recibir notificaciones push |
| [CU-08.2](../../../docs/modulos/M07-notificaciones-alertas/casos-de-uso/CU-08.2-consultar-la-bandeja-de-notificaciones.md) | Consultar la bandeja de notificaciones |
| [CU-08.3](../../../docs/modulos/M07-notificaciones-alertas/casos-de-uso/CU-08.3-alertar-por-pedidos-sin-leer-o-sin-tomar.md) | Alertar por pedidos sin leer o sin tomar |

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

- `alertas_por_plazo` en `management/commands/`
- `reintentar_push` en `management/commands/` (cron, ADR-11, `docs/arquitectura/infraestructura/entorno-desarrollo.md`).
