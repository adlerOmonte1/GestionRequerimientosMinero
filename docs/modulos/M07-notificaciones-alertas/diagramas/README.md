# M07 · Notificaciones y alertas · Diagramas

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
| [CU-08.1](secuencia/CU-08.1-recibir-notificaciones-push.md) | Recibir notificaciones push |
| [CU-08.2](secuencia/CU-08.2-consultar-la-bandeja-de-notificaciones.md) | Consultar la bandeja de notificaciones |
| [CU-08.3](secuencia/CU-08.3-alertar-por-pedidos-sin-leer-o-sin-tomar.md) | Alertar por pedidos sin leer o sin tomar |

## Pantallas (D05)

- W03 · Inicio · Personal de Oficina: ![W03](../../../expediente/img/D05/figura-04-w03-inicio-personal-de-oficina.png)
- W11 · Bandeja de pendientes: ![W11](../../../expediente/img/D05/figura-12-w11-bandeja-de-pendientes.png)
- W25 · Notificaciones: ![W25](../../../expediente/img/D05/figura-26-w25-notificaciones.png)
- W31 · Parámetros: ![W31](../../../expediente/img/D05/figura-32-w31-parametros.png)

## Originales del expediente (D08)

Imágenes de referencia. Si difieren de los diagramas Mermaid, se corrige primero el Mermaid con el visto bueno del usuario y se anota en `docs/pendientes.md`.

- Figura 13: ![secuencia-tareas-programadas-con-cron](../../../expediente/img/D08/figura-13-secuencia-tareas-programadas-con-cron.png)
