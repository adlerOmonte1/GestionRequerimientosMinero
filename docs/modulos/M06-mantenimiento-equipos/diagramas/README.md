# M06 · Mantenimiento de equipos · Diagramas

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
| [CU-07.1](secuencia/CU-07.1-reportar-la-falla-de-un-equipo.md) | Reportar la falla de un equipo |
| [CU-07.2](secuencia/CU-07.2-seguir-los-estados-de-la-orden-de-mantenimiento.md) | Seguir los estados de la orden de mantenimiento |
| [CU-07.3](secuencia/CU-07.3-registrar-quien-traslada-entrega-o-recoge-un-equip.md) | Registrar quién traslada, entrega o recoge un equipo |
| [CU-07.4](secuencia/CU-07.4-incluir-equipos-en-los-despachos.md) | Incluir equipos en los despachos |
| [CU-07.5](secuencia/CU-07.5-registrar-talleres.md) | Registrar talleres |
| [CU-07.6](secuencia/CU-07.6-dar-de-baja-un-equipo-sin-reparacion.md) | Dar de baja un equipo sin reparación |
| [CU-07.7](secuencia/CU-07.7-medir-los-tiempos-de-mantenimiento.md) | Medir los tiempos de mantenimiento |
| [CU-07.8](secuencia/CU-07.8-consultar-los-equipos-en-mantenimiento.md) | Consultar los equipos en mantenimiento |

## Estados

Las máquinas de estado son una sola para todo el sistema y están en [docs/diagramas/estados.md](../../../diagramas/estados.md). Este módulo usa:

- Estados de la orden de mantenimiento

## Pantallas (D05)

- W22 · Mantenimiento: ![W22](../../../expediente/img/D05/figura-23-w22-mantenimiento.png)
- W23 · Reportar falla: ![W23](../../../expediente/img/D05/figura-24-w23-reportar-falla.png)
- W24 · Orden de mantenimiento: ![W24](../../../expediente/img/D05/figura-25-w24-orden-de-mantenimiento.png)

## Originales del expediente (D08)

Imágenes de referencia. Si difieren de los diagramas Mermaid, se corrige primero el Mermaid con el visto bueno del usuario y se anota en `docs/pendientes.md`.

- Figura 12: ![secuencia-reportar-una-falla-y-cambiar-la-etapa-de](../../../expediente/img/D08/figura-12-secuencia-reportar-una-falla-y-cambiar-la-etapa-de.png)
- Figura 16: ![diagrama-de-estados-de-la-orden-de-mantenimiento](../../../expediente/img/D08/figura-16-diagrama-de-estados-de-la-orden-de-mantenimiento.png)
