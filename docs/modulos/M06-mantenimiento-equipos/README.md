# M06 · Mantenimiento de equipos

| Campo | Valor |
|---|---|
| Épica | E06 |
| Historias | HU07 Seguir los equipos en mantenimiento |
| Puntos | 28 |
| Requerimientos | RF32, RF33, RF34, RF35, RF36, RF37, RF38, RF39, RF40 |
| Reglas de negocio citadas | RN26 |
| App del backend | `backend/apps/mantenimiento` |
| Módulo del frontend | Mantenimiento |

## Contenido

- [hu.md](hu.md): historias de usuario con todos sus criterios.
- [requerimientos/](requerimientos/README.md): un archivo por RF, más RNF y reglas de negocio.
- [casos-de-uso/](casos-de-uso/README.md): un caso de uso por funcionalidad.
- [diagramas/](diagramas/README.md): actividad del módulo, secuencia por caso de uso y pantallas.
- [AGENTS.md](AGENTS.md): reglas para programar este módulo.

## Trazabilidad

| Caso de uso | RF | Pantallas | Endpoints | Sprint |
|---|---|---|---|---|
| [CU-07.1](casos-de-uso/CU-07.1-reportar-la-falla-de-un-equipo.md) Reportar la falla de un equipo | RF32, RF33 | ver historia | `GET y POST /ordenes/ · GET /ordenes/{codigo}/`<br>`GET y POST /equipos/ · GET /equipos/ubicacion/ · GET /equipos/{id}/historial/` | Sprint 4 |
| [CU-07.2](casos-de-uso/CU-07.2-seguir-los-estados-de-la-orden-de-mantenimiento.md) Seguir los estados de la orden de mantenimiento | RF34 | ver historia | `GET y POST /ordenes/ · GET /ordenes/{codigo}/` | Sprint 4 |
| [CU-07.3](casos-de-uso/CU-07.3-registrar-quien-traslada-entrega-o-recoge-un-equip.md) Registrar quién traslada, entrega o recoge un equipo | RF35 | ver historia | `POST /ordenes/{codigo}/cambiar-etapa/` | Sprint 4 |
| [CU-07.4](casos-de-uso/CU-07.4-incluir-equipos-en-los-despachos.md) Incluir equipos en los despachos | RF36 | ver historia | pendiente | Sprint 4 |
| [CU-07.5](casos-de-uso/CU-07.5-registrar-talleres.md) Registrar talleres | RF37 | ver historia | `POST /ordenes/{codigo}/cambiar-etapa/` | Sprint 4 |
| [CU-07.6](casos-de-uso/CU-07.6-dar-de-baja-un-equipo-sin-reparacion.md) Dar de baja un equipo sin reparación | RF38 | ver historia | `POST /ordenes/{codigo}/dar-de-baja/` | Sprint 4 |
| [CU-07.7](casos-de-uso/CU-07.7-medir-los-tiempos-de-mantenimiento.md) Medir los tiempos de mantenimiento | RF39 | ver historia | `GET /ordenes/{codigo}/tiempos/` | Sprint 4 |
| [CU-07.8](casos-de-uso/CU-07.8-consultar-los-equipos-en-mantenimiento.md) Consultar los equipos en mantenimiento | RF40 | ver historia | `GET y POST /equipos/ · GET /equipos/ubicacion/ · GET /equipos/{id}/historial/` | Sprint 5 |

### Pantallas (D05)

| Pantalla | Perfil | Ruta | Historias |
|---|---|---|---|
| W22 Mantenimiento | Todos | `#/mantenimiento` | HU07 |
| W23 Reportar falla | Unidad minera | `#/mantenimiento/reportar` | HU07 |
| W24 Orden de mantenimiento | Oficina | `#/mantenimiento/MAN-…` | HU07 |

### Diseño

- HU07 · clases (D08 §10): OrdenViewSet, ReportarFalla, CambiarEtapaOrden, DarDeBajaEquipo, MaquinaEstadoOrden, Responsable, CalculadoraTiempos
- HU07 · tablas (D07 §14): equipo, tipo_equipo, orden_mantenimiento, historial_estado_orden, taller_externo, v_equipo_ubicacion, v_tiempo_etapa_orden
