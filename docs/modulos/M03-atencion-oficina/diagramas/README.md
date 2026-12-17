# M03 · Atención en la oficina · Diagramas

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
| [CU-03.1](secuencia/CU-03.1-ver-la-bandeja-de-pendientes-de-la-oficina.md) | Ver la bandeja de pendientes de la oficina |
| [CU-03.2](secuencia/CU-03.2-registrar-la-lectura-de-un-pedido.md) | Registrar la lectura de un pedido |
| [CU-04.1](secuencia/CU-04.1-decidir-la-atencion-de-cada-item.md) | Decidir la atención de cada ítem |
| [CU-04.2](secuencia/CU-04.2-asignar-y-reasignar-responsables.md) | Asignar y reasignar responsables |
| [CU-04.3](secuencia/CU-04.3-marcar-un-item-como-comprado.md) | Marcar un ítem como comprado |
| [CU-04.4](secuencia/CU-04.4-atender-parcialmente-un-item.md) | Atender parcialmente un ítem |
| [CU-04.5](secuencia/CU-04.5-marcar-un-item-como-no-enviado-y-reevaluarlo.md) | Marcar un ítem como no enviado y reevaluarlo |
| [CU-04.6](secuencia/CU-04.6-postergar-un-item.md) | Postergar un ítem |
| [CU-04.7](secuencia/CU-04.7-registrar-el-monto-de-lo-comprado.md) | Registrar el monto de lo comprado |
| [CU-04.8](secuencia/CU-04.8-conocer-el-estado-calculado-del-pedido.md) | Conocer el estado calculado del pedido |

## Estados

Las máquinas de estado son una sola para todo el sistema y están en [docs/diagramas/estados.md](../../../diagramas/estados.md). Este módulo usa:

- Estados del ítem
- Estado calculado del pedido

## Pantallas (D05)

- W02 · Inicio · Personal de Unidad Minera: ![W02](../../../expediente/img/D05/figura-03-w02-inicio-personal-de-unidad-minera.png)
- W03 · Inicio · Personal de Oficina: ![W03](../../../expediente/img/D05/figura-04-w03-inicio-personal-de-oficina.png)
- W08 · Detalle del pedido · Unidad minera: ![W08](../../../expediente/img/D05/figura-09-w08-detalle-del-pedido-unidad-minera.png)
- W09 · Detalle del pedido · Oficina: ![W09](../../../expediente/img/D05/figura-10-w09-detalle-del-pedido-oficina.png)
- W10 · Modal «Decidir la atención»: ![W10](../../../expediente/img/D05/figura-11-w10-modal-decidir-la-atencion.png)
- W11 · Bandeja de pendientes: ![W11](../../../expediente/img/D05/figura-12-w11-bandeja-de-pendientes.png)
- W12 · Mis encargos: ![W12](../../../expediente/img/D05/figura-13-w12-mis-encargos.png)
- W13 · Bandeja de no enviados: ![W13](../../../expediente/img/D05/figura-14-w13-bandeja-de-no-enviados.png)
- W14 · Pedido por llamada: ![W14](../../../expediente/img/D05/figura-15-w14-pedido-por-llamada.png)
- W32 · Móvil · Inicio de la unidad minera: ![W32](../../../expediente/img/D05/figura-33-w32-movil-inicio-de-la-unidad-minera.png)

## Originales del expediente (D08)

Imágenes de referencia. Si difieren de los diagramas Mermaid, se corrige primero el Mermaid con el visto bueno del usuario y se anota en `docs/pendientes.md`.

- Figura 9: ![secuencia-decidir-la-atencion-de-un-item-con-contro](../../../expediente/img/D08/figura-09-secuencia-decidir-la-atencion-de-un-item-con-contro.png)
- Figura 15: ![diagrama-de-estados-del-pedido-estado-calculado-a](../../../expediente/img/D08/figura-15-diagrama-de-estados-del-pedido-estado-calculado-a.png)
- Figura 14: ![diagrama-de-estados-del-item-del-pedido](../../../expediente/img/D08/figura-14-diagrama-de-estados-del-item-del-pedido.png)
