# M02 · Registro de pedidos

| Campo | Valor |
|---|---|
| Épica | E02 |
| Historias | HU02 Registrar y gestionar los pedidos de la unidad minera |
| Puntos | 33 |
| Requerimientos | RF05, RF06, RF07, RF08, RF09, RF10, RF11, RF12, RF13 |
| Reglas de negocio citadas | RN20 |
| App del backend | `backend/apps/pedidos` |
| Módulo del frontend | Pedidos |

## Contenido

- [hu.md](hu.md): historias de usuario con todos sus criterios.
- [requerimientos/](requerimientos/README.md): un archivo por RF, más RNF y reglas de negocio.
- [casos-de-uso/](casos-de-uso/README.md): un caso de uso por funcionalidad.
- [diagramas/](diagramas/README.md): actividad del módulo, secuencia por caso de uso y pantallas.
- [AGENTS.md](AGENTS.md): reglas para programar este módulo.

## Trazabilidad

| Caso de uso | RF | Pantallas | Endpoints | Sprint |
|---|---|---|---|---|
| [CU-02.1](casos-de-uso/CU-02.1-registrar-un-pedido-con-sus-items.md) Registrar un pedido con sus ítems | RF05, RF06 | ver historia | `POST /pedidos/` | Sprint 1 |
| [CU-02.2](casos-de-uso/CU-02.2-recibir-sugerencias-del-catalogo-al-escribir.md) Recibir sugerencias del catálogo al escribir | RF07 | ver historia | `POST /pedidos/` | Sprint 4 |
| [CU-02.3](casos-de-uso/CU-02.3-guardar-borradores-sin-conexion-y-enviarlos-sin-du.md) Guardar borradores sin conexión y enviarlos sin duplicados | RF08 | ver historia | `POST /pedidos/` | Sprint 2 |
| [CU-02.4](casos-de-uso/CU-02.4-registrar-un-pedido-a-nombre-del-solicitante.md) Registrar un pedido a nombre del solicitante | RF09 | ver historia | `POST /pedidos/` | Sprint 2 |
| [CU-02.5](casos-de-uso/CU-02.5-corregir-un-item-y-agregar-items.md) Corregir un ítem y agregar ítems | RF10 | ver historia | `POST /pedidos/{codigo}/agregar-items/`<br>`PATCH /items/{id}/` | Sprint 4 |
| [CU-02.6](casos-de-uso/CU-02.6-anular-un-item-o-un-pedido-antes-del-despacho.md) Anular un ítem o un pedido antes del despacho | RF11 | ver historia | `POST /pedidos/{codigo}/anular/`<br>`POST /items/{id}/anular/` | Sprint 3 |
| [CU-02.7](casos-de-uso/CU-02.7-responder-las-consultas-de-la-oficina.md) Responder las consultas de la oficina | RF12 | ver historia | `POST /items/{id}/responder/` | Sprint 2 |
| [CU-02.8](casos-de-uso/CU-02.8-consultar-los-pedidos-y-su-estado.md) Consultar los pedidos y su estado | RF13 | ver historia | `GET /pedidos/ · GET /pedidos/{codigo}/` | Sprint 1 |

### Pantallas (D05)

| Pantalla | Perfil | Ruta | Historias |
|---|---|---|---|
| W02 Inicio · Personal de Unidad Minera | Unidad minera | `#/inicio` | HU02, HU03, HU06 |
| W05 Nuevo pedido | Unidad minera | `#/nuevo` | HU02 |
| W06 Borradores en este teléfono | Unidad minera | `#/borradores` | HU02 |
| W07 Pedidos | Todos | `#/pedidos` | HU02, HU09 |
| W08 Detalle del pedido · Unidad minera | Unidad minera | `#/pedidos/PED-…` | HU02, HU03, HU04 |
| W32 Móvil · Inicio de la unidad minera | Unidad minera | `#/inicio (≤760 px)` | HU02, HU03, HU06 |
| W33 Móvil · Nuevo pedido sin conexión | Unidad minera | `#/nuevo (≤760 px)` | HU02 |

### Diseño

- HU02 · clases (D08 §10): PedidoViewSet, RegistrarPedido, EditarItem, AnularItem, AnularPedido, GeneradorCodigo, BorradoresService, SincronizacionService
- HU02 · tablas (D07 §14): pedido, pedido_item, item_catalogo, consulta_item, historial_estado_pedido, contador_correlativo
