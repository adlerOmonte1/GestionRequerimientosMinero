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
repositories/  consultas de solo lectura (vigentes, todos, existe_…)
services/      casos de uso: funciones agrupadas por tema; validadores.py y _eventos.py (ADR-20)
serializers/   formato JSON
views/         ViewSets: entrada y salida HTTP
tests/         una prueba por criterio de aceptación
```

`views → services → repositories → models` (ADR-20). Reglas de escritura: skills `codigo-legible` y `solid-buenas-practicas-backend`.

## Cómo le llega lo que pasa

No importa ninguna app: se suscribe al publicador de eventos (`apps.py`). Cada evento trae en `para_avisar` los implicados y los textos cortos; `services/mensajes.py` decide el título y el mensaje, y `services/avisos.py` guarda la bandeja en la misma transacción. El Web Push sale al confirmarla (`services/push.py`).

## Comandos

| Comando | Cuándo |
|---|---|
| `reintentar_push` | Cron, cada 5 minutos (`infra/cron/`) |
| `generar_claves_vapid` | A mano, una vez por entorno |

`alertas_por_plazo` vive en `apps/pedidos`, que conoce los pedidos y los plazos.
