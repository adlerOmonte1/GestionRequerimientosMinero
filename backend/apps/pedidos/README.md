# apps/pedidos

| Campo | Valor |
|---|---|
| Módulo | [M02](../../../docs/modulos/M02-registro-pedidos/README.md) |
| Historias | HU02 |
| Puede importar de | common, cuentas, catalogos (D08 §4.1) |
| Tablas | Las de sus historias en [diseno-por-historia.md](../../../docs/trazabilidad/diseno-por-historia.md) y [entidad-relacion.md](../../../docs/diagramas/entidad-relacion.md); se crean con la skill `modelos-desde-er` |

## Casos de uso

| Caso de uso | Nombre |
|---|---|
| [CU-02.1](../../../docs/modulos/M02-registro-pedidos/casos-de-uso/CU-02.1-registrar-un-pedido-con-sus-items.md) | Registrar un pedido con sus ítems |
| [CU-02.2](../../../docs/modulos/M02-registro-pedidos/casos-de-uso/CU-02.2-recibir-sugerencias-del-catalogo-al-escribir.md) | Recibir sugerencias del catálogo al escribir |
| [CU-02.3](../../../docs/modulos/M02-registro-pedidos/casos-de-uso/CU-02.3-guardar-borradores-sin-conexion-y-enviarlos-sin-du.md) | Guardar borradores sin conexión y enviarlos sin duplicados |
| [CU-02.4](../../../docs/modulos/M02-registro-pedidos/casos-de-uso/CU-02.4-registrar-un-pedido-a-nombre-del-solicitante.md) | Registrar un pedido a nombre del solicitante |
| [CU-02.5](../../../docs/modulos/M02-registro-pedidos/casos-de-uso/CU-02.5-corregir-un-item-y-agregar-items.md) | Corregir un ítem y agregar ítems |
| [CU-02.6](../../../docs/modulos/M02-registro-pedidos/casos-de-uso/CU-02.6-anular-un-item-o-un-pedido-antes-del-despacho.md) | Anular un ítem o un pedido antes del despacho |
| [CU-02.7](../../../docs/modulos/M02-registro-pedidos/casos-de-uso/CU-02.7-responder-las-consultas-de-la-oficina.md) | Responder las consultas de la oficina |
| [CU-02.8](../../../docs/modulos/M02-registro-pedidos/casos-de-uso/CU-02.8-consultar-los-pedidos-y-su-estado.md) | Consultar los pedidos y su estado |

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
