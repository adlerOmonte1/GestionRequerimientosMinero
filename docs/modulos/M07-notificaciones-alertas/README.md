# M07 · Notificaciones y alertas

| Campo | Valor |
|---|---|
| Épica | E07 |
| Historias | HU08 Recibir notificaciones y alertas |
| Puntos | 14 |
| Requerimientos | RF41, RF42, RF43 |
| Reglas de negocio citadas | — |
| App del backend | `backend/apps/notificaciones` |
| Módulo del frontend | Reportes y bandeja (ruta /notificaciones) |

## Contenido

- [hu.md](hu.md): historias de usuario con todos sus criterios.
- [requerimientos/](requerimientos/README.md): un archivo por RF, más RNF y reglas de negocio.
- [casos-de-uso/](casos-de-uso/README.md): un caso de uso por funcionalidad.
- [diagramas/](diagramas/README.md): actividad del módulo, secuencia por caso de uso y pantallas.
- [AGENTS.md](AGENTS.md): reglas para programar este módulo.

## Trazabilidad

| Caso de uso | RF | Pantallas | Endpoints | Sprint |
|---|---|---|---|---|
| [CU-08.1](casos-de-uso/CU-08.1-recibir-notificaciones-push.md) Recibir notificaciones push | RF41 | ver historia | `POST /suscripciones-push/` | Sprint 2 |
| [CU-08.2](casos-de-uso/CU-08.2-consultar-la-bandeja-de-notificaciones.md) Consultar la bandeja de notificaciones | RF42 | ver historia | `GET /notificaciones/ · POST /notificaciones/{id}/leida/` | Sprint 4 |
| [CU-08.3](casos-de-uso/CU-08.3-alertar-por-pedidos-sin-leer-o-sin-tomar.md) Alertar por pedidos sin leer o sin tomar | RF43 | ver historia | pendiente | Sprint 5 |

### Pantallas (D05)

| Pantalla | Perfil | Ruta | Historias |
|---|---|---|---|
| W03 Inicio · Personal de Oficina | Oficina | `#/inicio` | HU03, HU04, HU08 |
| W11 Bandeja de pendientes | Oficina | `#/bandeja` | HU03, HU04, HU06, HU08 |
| W25 Notificaciones | Todos | `#/notificaciones` | HU08 |
| W31 Parámetros | Administrador | `#/parametros` | HU01, HU08 |

### Diseño

- HU08 · clases (D08 §10): SuscriptorNotificaciones, FabricaMensajes, CanalBandeja, CanalWebPush, comandos de cron, NotificacionesPushService
- HU08 · tablas (D07 §14): notificacion, suscripcion_push, parametro_sistema
