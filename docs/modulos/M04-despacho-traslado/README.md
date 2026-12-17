# M04 · Despacho y traslado

| Campo | Valor |
|---|---|
| Épica | E04 |
| Historias | HU05 Despachar con vehículo, conductor y guía impresa |
| Puntos | 20 |
| Requerimientos | RF27, RF24, RF25, RF26, RF28, RF54 |
| Reglas de negocio citadas | RN23 |
| App del backend | `backend/apps/despachos` |
| Módulo del frontend | Despachos |

## Contenido

- [hu.md](hu.md): historias de usuario con todos sus criterios.
- [requerimientos/](requerimientos/README.md): un archivo por RF, más RNF y reglas de negocio.
- [casos-de-uso/](casos-de-uso/README.md): un caso de uso por funcionalidad.
- [diagramas/](diagramas/README.md): actividad del módulo, secuencia por caso de uso y pantallas.
- [AGENTS.md](AGENTS.md): reglas para programar este módulo.

## Trazabilidad

| Caso de uso | RF | Pantallas | Endpoints | Sprint |
|---|---|---|---|---|
| [CU-05.1](casos-de-uso/CU-05.1-registrar-vehiculos-con-su-conductor-habitual.md) Registrar vehículos con su conductor habitual | RF27 | ver historia | `GET y POST /vehiculos/ · GET /vehiculos/{id}/historial/` | Sprint 3 |
| [CU-05.2](casos-de-uso/CU-05.2-registrar-un-despacho.md) Registrar un despacho | RF24, RF25 | ver historia | `GET y POST /despachos/ · GET /despachos/{codigo}/`<br>`POST /despachos/{codigo}/confirmar-salida/` | Sprint 3 |
| [CU-05.3](casos-de-uso/CU-05.3-imprimir-la-guia-de-despacho.md) Imprimir la guía de despacho | RF26 | ver historia | `GET /despachos/{codigo}/guia/` | Sprint 3 |
| [CU-05.4](casos-de-uso/CU-05.4-consultar-salidas-y-llegadas-por-vehiculo.md) Consultar salidas y llegadas por vehículo | RF28 | ver historia | `GET y POST /vehiculos/ · GET /vehiculos/{id}/historial/` | Sprint 5 |
| [CU-05.5](casos-de-uso/CU-05.5-anular-un-despacho.md) Anular un despacho | RF54 | ver historia | `POST /despachos/{codigo}/anular/` | Sprint 5 |

### Pantallas (D05)

| Pantalla | Perfil | Ruta | Historias |
|---|---|---|---|
| W15 Despachos | Todos | `#/despachos` | HU05 |
| W16 Nuevo despacho | Oficina | `#/despachos/nuevo` | HU05 |
| W17 Guía de despacho | Oficina | `#/guia (modal A4)` | HU05 |
| W18 Detalle de despacho en tránsito | Todos | `#/despachos/DES-…` | HU05, HU06 |
| W21 Vehículos | Oficina | `#/vehiculos` | HU05 |

### Diseño

- HU05 · clases (D08 §10): DespachoViewSet, RegistrarDespacho, GenerarGuia, ConfirmarSalida, AnularDespacho, DivisorLineas, MaquinaEstadoDespacho
- HU05 · tablas (D07 §14): despacho, despacho_detalle, vehiculo, chofer, tipo_vehiculo, v_vehiculo, contador_correlativo
