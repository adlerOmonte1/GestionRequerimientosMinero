# M04 · Despacho y traslado · Diagramas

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
| [CU-05.1](secuencia/CU-05.1-registrar-vehiculos-con-su-conductor-habitual.md) | Registrar vehículos con su conductor habitual |
| [CU-05.2](secuencia/CU-05.2-registrar-un-despacho.md) | Registrar un despacho |
| [CU-05.3](secuencia/CU-05.3-imprimir-la-guia-de-despacho.md) | Imprimir la guía de despacho |
| [CU-05.4](secuencia/CU-05.4-consultar-salidas-y-llegadas-por-vehiculo.md) | Consultar salidas y llegadas por vehículo |
| [CU-05.5](secuencia/CU-05.5-anular-un-despacho.md) | Anular un despacho |

## Estados

Las máquinas de estado son una sola para todo el sistema y están en [docs/diagramas/estados.md](../../../diagramas/estados.md). Este módulo usa:

- Estados del despacho
- Estados del ítem

## Pantallas (D05)

- W15 · Despachos: ![W15](../../../expediente/img/D05/figura-16-w15-despachos.png)
- W16 · Nuevo despacho: ![W16](../../../expediente/img/D05/figura-17-w16-nuevo-despacho.png)
- W17 · Guía de despacho: ![W17](../../../expediente/img/D05/figura-18-w17-guia-de-despacho.png)
- W18 · Detalle de despacho en tránsito: ![W18](../../../expediente/img/D05/figura-19-w18-detalle-de-despacho-en-transito.png)
- W21 · Vehículos: ![W21](../../../expediente/img/D05/figura-22-w21-vehiculos.png)

## Originales del expediente (D08)

Imágenes de referencia. Si difieren de los diagramas Mermaid, se corrige primero el Mermaid con el visto bueno del usuario y se anota en `docs/pendientes.md`.

- Figura 10: ![secuencia-registrar-un-despacho-con-items-equipos](../../../expediente/img/D08/figura-10-secuencia-registrar-un-despacho-con-items-equipos.png)
- Figura 17: ![diagrama-de-estados-del-despacho](../../../expediente/img/D08/figura-17-diagrama-de-estados-del-despacho.png)
