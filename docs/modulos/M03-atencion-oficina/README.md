# M03 · Atención en la oficina

| Campo | Valor |
|---|---|
| Épica | E03 |
| Historias | HU03 Recibir y leer los pedidos en la oficina, HU04 Decidir y gestionar la atención de cada ítem |
| Puntos | 40 |
| Requerimientos | RF14, RF15, RF16, RF17, RF18, RF19, RF20, RF21, RF23 (RF22 retirado) |
| Reglas de negocio citadas | RN02, RN07, RN08, RN22, RN25 |
| App del backend | `backend/apps/atencion`, `backend/apps/pedidos` (lectura) |
| Módulo del frontend | Atención |

## Contenido

- [hu.md](hu.md): historias de usuario con todos sus criterios.
- [requerimientos/](requerimientos/README.md): un archivo por RF, más RNF y reglas de negocio.
- [casos-de-uso/](casos-de-uso/README.md): un caso de uso por funcionalidad.
- [diagramas/](diagramas/README.md): actividad del módulo, secuencia por caso de uso y pantallas.
- [AGENTS.md](AGENTS.md): reglas para programar este módulo.

## Trazabilidad

| Caso de uso | RF | Pantallas | Endpoints | Sprint |
|---|---|---|---|---|
| [CU-03.1](casos-de-uso/CU-03.1-ver-la-bandeja-de-pendientes-de-la-oficina.md) Ver la bandeja de pendientes de la oficina | RF14 | ver historia | pendiente | Sprint 1 |
| [CU-03.2](casos-de-uso/CU-03.2-registrar-la-lectura-de-un-pedido.md) Registrar la lectura de un pedido | RF15 | ver historia | `POST /pedidos/{codigo}/leido/` | Sprint 1 |
| [CU-04.1](casos-de-uso/CU-04.1-decidir-la-atencion-de-cada-item.md) Decidir la atención de cada ítem | RF16 | ver historia | `POST /items/{id}/decidir/`<br>`POST /items/{id}/revertir/` | Sprint 2 |
| [CU-04.2](casos-de-uso/CU-04.2-asignar-y-reasignar-responsables.md) Asignar y reasignar responsables | RF17 | ver historia | `POST /items/{id}/asignar/` | Sprint 2 |
| [CU-04.3](casos-de-uso/CU-04.3-marcar-un-item-como-comprado.md) Marcar un ítem como comprado | RF18 | ver historia | `POST /items/{id}/marcar-comprado/` | Sprint 2 |
| [CU-04.4](casos-de-uso/CU-04.4-atender-parcialmente-un-item.md) Atender parcialmente un ítem | RF19 | ver historia | `POST /items/{id}/decidir/` | Sprint 3 |
| [CU-04.5](casos-de-uso/CU-04.5-marcar-un-item-como-no-enviado-y-reevaluarlo.md) Marcar un ítem como no enviado y reevaluarlo | RF20 | ver historia | `POST /items/{id}/decidir/`<br>`POST /items/{id}/reevaluar/` | Sprint 3 |
| [CU-04.6](casos-de-uso/CU-04.6-postergar-un-item.md) Postergar un ítem | RF21 | ver historia | `POST /items/{id}/decidir/`<br>`POST /items/{id}/revertir/` | Sprint 4 |
| [CU-04.7](casos-de-uso/CU-04.7-registrar-el-monto-de-lo-comprado.md) ~~Registrar el monto de lo comprado~~ **Retirado** | RF22 (retirado) | — | — | — |
| [CU-04.8](casos-de-uso/CU-04.8-conocer-el-estado-calculado-del-pedido.md) Conocer el estado calculado del pedido | RF23 | ver historia | pendiente | Sprint 2 |

### Pantallas (D05)

| Pantalla | Perfil | Ruta | Historias |
|---|---|---|---|
| W02 Inicio · Personal de Unidad Minera | Unidad minera | `#/inicio` | HU02, HU03, HU06 |
| W03 Inicio · Personal de Oficina | Oficina | `#/inicio` | HU03, HU04, HU08 |
| W08 Detalle del pedido · Unidad minera | Unidad minera | `#/pedidos/PED-…` | HU02, HU03, HU04 |
| W09 Detalle del pedido · Oficina | Oficina | `#/pedidos/PED-…` | HU03, HU04 |
| W10 Modal «Decidir la atención» | Oficina | `#/pedidos/PED-… (modal)` | HU04 |
| W11 Bandeja de pendientes | Oficina | `#/bandeja` | HU03, HU04, HU06, HU08 |
| W12 Mis encargos | Oficina | `#/compras` | HU04 |
| W13 Bandeja de no enviados | Oficina | `#/noenviados` | HU04 |
| W14 Pedido por llamada | Oficina | `#/nuevo` | HU04 |
| W32 Móvil · Inicio de la unidad minera | Unidad minera | `#/inicio (≤760 px)` | HU02, HU03, HU06 |

### Diseño

- HU03 · clases (D08 §10): MarcarLeido, PedidoRepositorio.bandeja_oficina, CalculadoraEstadoPedido
- HU03 · tablas (D07 §14): pedido_lectura, pedido, historial_estado_pedido
- HU04 · clases (D08 §10): DecidirAtencionItem, 7 estrategias, AsignarResponsables, MarcarComprado, RevertirDecision, ReevaluarNoEnviado, MaquinaEstadoItem
- HU04 · tablas (D07 §14): pedido_item, asignacion_item, consulta_item, historial_estado_item, motivo_no_envio, calcular_estado_pedido, v_pedido_resumen
