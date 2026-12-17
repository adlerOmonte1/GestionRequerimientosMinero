# M02 · Registro de pedidos · Diagramas

Todos los diagramas están en Mermaid dentro de Markdown: GitHub los dibuja solos y cualquier IA los lee como texto, así que sirven para validar el código contra la documentación.

```text
diagramas/
├── README.md       este índice
├── actividad.md    flujo completo del módulo, con carriles
└── secuencia/      un diagrama por caso de uso
```

Los diagramas que valen para todo el sistema están en [docs/diagramas/](../../../diagramas/README.md): casos de uso, entidad-relación (clases de datos) y estados.

## Actividad

- [Diagrama de actividad del módulo](actividad.md)

## Secuencia (un diagrama por caso de uso)

| Caso de uso | Nombre |
|---|---|
| [CU-02.1](secuencia/CU-02.1-registrar-un-pedido-con-sus-items.md) | Registrar un pedido con sus ítems |
| [CU-02.2](secuencia/CU-02.2-recibir-sugerencias-del-catalogo-al-escribir.md) | Recibir sugerencias del catálogo al escribir |
| [CU-02.3](secuencia/CU-02.3-guardar-borradores-sin-conexion-y-enviarlos-sin-du.md) | Guardar borradores sin conexión y enviarlos sin duplicados |
| [CU-02.4](secuencia/CU-02.4-registrar-un-pedido-a-nombre-del-solicitante.md) | Registrar un pedido a nombre del solicitante |
| [CU-02.5](secuencia/CU-02.5-corregir-un-item-y-agregar-items.md) | Corregir un ítem y agregar ítems |
| [CU-02.6](secuencia/CU-02.6-anular-un-item-o-un-pedido-antes-del-despacho.md) | Anular un ítem o un pedido antes del despacho |
| [CU-02.7](secuencia/CU-02.7-responder-las-consultas-de-la-oficina.md) | Responder las consultas de la oficina |
| [CU-02.8](secuencia/CU-02.8-consultar-los-pedidos-y-su-estado.md) | Consultar los pedidos y su estado |

## Estados

Las máquinas de estado son una sola para todo el sistema y están en [docs/diagramas/estados.md](../../../diagramas/estados.md). Este módulo usa:

- Estados del ítem
- Estado calculado del pedido

## Pantallas (D05)

- W02 · Inicio · Personal de Unidad Minera: ![W02](../../../expediente/img/D05/figura-03-w02-inicio-personal-de-unidad-minera.png)
- W05 · Nuevo pedido: ![W05](../../../expediente/img/D05/figura-06-w05-nuevo-pedido.png)
- W06 · Borradores en este teléfono: ![W06](../../../expediente/img/D05/figura-07-w06-borradores-en-este-telefono.png)
- W07 · Pedidos: ![W07](../../../expediente/img/D05/figura-08-w07-pedidos.png)
- W08 · Detalle del pedido · Unidad minera: ![W08](../../../expediente/img/D05/figura-09-w08-detalle-del-pedido-unidad-minera.png)
- W32 · Móvil · Inicio de la unidad minera: ![W32](../../../expediente/img/D05/figura-33-w32-movil-inicio-de-la-unidad-minera.png)
- W33 · Móvil · Nuevo pedido sin conexión: ![W33](../../../expediente/img/D05/figura-34-w33-movil-nuevo-pedido-sin-conexion.png)

## Originales del expediente (D08)

Imágenes de referencia. Si difieren de los diagramas Mermaid, se corrige primero el Mermaid con el visto bueno del usuario y se anota en `docs/pendientes.md`.

- Figura 8: ![secuencia-registrar-un-pedido-sin-duplicados](../../../expediente/img/D08/figura-08-secuencia-registrar-un-pedido-sin-duplicados.png)
- Figura 14: ![diagrama-de-estados-del-item-del-pedido](../../../expediente/img/D08/figura-14-diagrama-de-estados-del-item-del-pedido.png)
