# M05 · Recepción y faltantes · Diagramas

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
| [CU-06.1](secuencia/CU-06.1-confirmar-la-recepcion-item-por-item.md) | Confirmar la recepción ítem por ítem |
| [CU-06.2](secuencia/CU-06.2-devolver-los-faltantes-a-la-oficina.md) | Devolver los faltantes a la oficina |
| [CU-06.3](secuencia/CU-06.3-generar-la-reposicion-de-un-item-recibido-con-obse.md) | Generar la reposición de un ítem recibido con observación |

## Estados

Las máquinas de estado son una sola para todo el sistema y están en [docs/diagramas/estados.md](../../../diagramas/estados.md). Este módulo usa:

- Estados del ítem
- Estados del despacho

## Pantallas (D05)

- W02 · Inicio · Personal de Unidad Minera: ![W02](../../../expediente/img/D05/figura-03-w02-inicio-personal-de-unidad-minera.png)
- W11 · Bandeja de pendientes: ![W11](../../../expediente/img/D05/figura-12-w11-bandeja-de-pendientes.png)
- W18 · Detalle de despacho en tránsito: ![W18](../../../expediente/img/D05/figura-19-w18-detalle-de-despacho-en-transito.png)
- W19 · Recepción en la unidad minera: ![W19](../../../expediente/img/D05/figura-20-w19-recepcion-en-la-unidad-minera.png)
- W20 · Modal «Confirmar la recepción»: ![W20](../../../expediente/img/D05/figura-21-w20-modal-confirmar-la-recepcion.png)
- W32 · Móvil · Inicio de la unidad minera: ![W32](../../../expediente/img/D05/figura-33-w32-movil-inicio-de-la-unidad-minera.png)

## Originales del expediente (D08)

Imágenes de referencia. Si difieren de los diagramas Mermaid, se corrige primero el Mermaid con el visto bueno del usuario y se anota en `docs/pendientes.md`.

- Figura 11: ![secuencia-confirmar-la-recepcion-con-faltantes](../../../expediente/img/D08/figura-11-secuencia-confirmar-la-recepcion-con-faltantes.png)
- Figura 14: ![diagrama-de-estados-del-item-del-pedido](../../../expediente/img/D08/figura-14-diagrama-de-estados-del-item-del-pedido.png)
