# M05 · Recepción y faltantes

| Campo | Valor |
|---|---|
| Épica | E05 |
| Historias | HU06 Confirmar la recepción y resolver los faltantes |
| Puntos | 10 |
| Requerimientos | RF29, RF30, RF31 |
| Reglas de negocio citadas | RN24 |
| App del backend | `backend/apps/despachos` (recepción) |
| Módulo del frontend | Despachos (ruta /recepcion) |

## Contenido

- [hu.md](hu.md): historias de usuario con todos sus criterios.
- [requerimientos/](requerimientos/README.md): un archivo por RF, más RNF y reglas de negocio.
- [casos-de-uso/](casos-de-uso/README.md): un caso de uso por funcionalidad.
- [diagramas/](diagramas/README.md): actividad del módulo, secuencia por caso de uso y pantallas.
- [AGENTS.md](AGENTS.md): reglas para programar este módulo.

## Trazabilidad

| Caso de uso | RF | Pantallas | Endpoints | Sprint |
|---|---|---|---|---|
| [CU-06.1](casos-de-uso/CU-06.1-confirmar-la-recepcion-item-por-item.md) Confirmar la recepción ítem por ítem | RF29 | ver historia | `POST /despachos/{codigo}/recepcion/` | Sprint 3 |
| [CU-06.2](casos-de-uso/CU-06.2-devolver-los-faltantes-a-la-oficina.md) Devolver los faltantes a la oficina | RF30 | ver historia | `POST /despachos/{codigo}/recepcion/` | Sprint 3 |
| [CU-06.3](casos-de-uso/CU-06.3-generar-la-reposicion-de-un-item-recibido-con-obse.md) Generar la reposición de un ítem recibido con observación | RF31 | ver historia | `POST /despachos/{codigo}/recepcion/` | Sprint 5 |

### Pantallas (D05)

| Pantalla | Perfil | Ruta | Historias |
|---|---|---|---|
| W02 Inicio · Personal de Unidad Minera | Unidad minera | `#/inicio` | HU02, HU03, HU06 |
| W11 Bandeja de pendientes | Oficina | `#/bandeja` | HU03, HU04, HU06, HU08 |
| W18 Detalle de despacho en tránsito | Todos | `#/despachos/DES-…` | HU05, HU06 |
| W19 Recepción en la unidad minera | Unidad minera | `#/recepcion` | HU06 |
| W20 Modal «Confirmar la recepción» | Unidad minera | `#/recepcion (modal)` | HU06 |
| W32 Móvil · Inicio de la unidad minera | Unidad minera | `#/inicio (≤760 px)` | HU02, HU03, HU06 |

### Diseño

- HU06 · clases (D08 §10): ConfirmarRecepcion, GenerarReposicion, DivisorLineas
- HU06 · tablas (D07 §14): despacho_detalle (recepción), pedido_item (líneas de división y reposición), historial_estado_item
