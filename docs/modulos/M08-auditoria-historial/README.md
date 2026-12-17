# M08 · Auditoría e historial

| Campo | Valor |
|---|---|
| Épica | E08 |
| Historias | HU09 Consultar el historial y la auditoría |
| Puntos | 16 |
| Requerimientos | RF44, RF45, RF46, RF47 |
| Reglas de negocio citadas | — |
| App del backend | `backend/apps/auditoria` |
| Módulo del frontend | Reportes y bandeja (rutas /buscar, /auditoria) |

## Contenido

- [hu.md](hu.md): historias de usuario con todos sus criterios.
- [requerimientos/](requerimientos/README.md): un archivo por RF, más RNF y reglas de negocio.
- [casos-de-uso/](casos-de-uso/README.md): un caso de uso por funcionalidad.
- [diagramas/](diagramas/README.md): actividad del módulo, secuencia por caso de uso y pantallas.
- [AGENTS.md](AGENTS.md): reglas para programar este módulo.

## Trazabilidad

| Caso de uso | RF | Pantallas | Endpoints | Sprint |
|---|---|---|---|---|
| [CU-09.1](casos-de-uso/CU-09.1-auditar-cada-operacion.md) Auditar cada operación | RF44 | ver historia | pendiente | Sprint 1 |
| [CU-09.2](casos-de-uso/CU-09.2-ver-la-linea-de-tiempo-de-pedidos-items-y-ordenes.md) Ver la línea de tiempo de pedidos, ítems y órdenes | RF45 | ver historia | pendiente | Sprint 3 |
| [CU-09.3](casos-de-uso/CU-09.3-buscar-y-filtrar-pedidos-despachos-y-ordenes.md) Buscar y filtrar pedidos, despachos y órdenes | RF46 | ver historia | `GET /pedidos/ · GET /pedidos/{codigo}/` | Sprint 5 |
| [CU-09.4](casos-de-uso/CU-09.4-consultar-la-auditoria.md) Consultar la auditoría | RF47 | ver historia | pendiente | Sprint 5 |

### Pantallas (D05)

| Pantalla | Perfil | Ruta | Historias |
|---|---|---|---|
| W04 Inicio · Administrador | Administrador | `#/inicio` | HU09, HU10 |
| W07 Pedidos | Todos | `#/pedidos` | HU02, HU09 |
| W26 Búsqueda | Todos | `#/buscar?q=` | HU09 |
| W28 Auditoría | Administrador | `#/auditoria` | HU09 |

### Diseño

- HU09 · clases (D08 §10): SuscriptorAuditoria, ReceptorSesion, AuditoriaRepositorio, EventoAuditoria
- HU09 · tablas (D07 §14): evento_auditoria, historial_estado_pedido, historial_estado_item, historial_estado_orden
