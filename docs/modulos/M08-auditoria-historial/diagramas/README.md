# M08 · Auditoría e historial · Diagramas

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
| [CU-09.1](secuencia/CU-09.1-auditar-cada-operacion.md) | Auditar cada operación |
| [CU-09.2](secuencia/CU-09.2-ver-la-linea-de-tiempo-de-pedidos-items-y-ordenes.md) | Ver la línea de tiempo de pedidos, ítems y órdenes |
| [CU-09.3](secuencia/CU-09.3-buscar-y-filtrar-pedidos-despachos-y-ordenes.md) | Buscar y filtrar pedidos, despachos y órdenes |
| [CU-09.4](secuencia/CU-09.4-consultar-la-auditoria.md) | Consultar la auditoría |

## Pantallas (D05)

- W04 · Inicio · Administrador: ![W04](../../../expediente/img/D05/figura-05-w04-inicio-administrador.png)
- W07 · Pedidos: ![W07](../../../expediente/img/D05/figura-08-w07-pedidos.png)
- W26 · Búsqueda: ![W26](../../../expediente/img/D05/figura-27-w26-busqueda.png)
- W28 · Auditoría: ![W28](../../../expediente/img/D05/figura-29-w28-auditoria.png)
