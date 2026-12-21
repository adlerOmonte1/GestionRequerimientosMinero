# apps/mantenimiento

| Campo | Valor |
|---|---|
| Módulo | [M06](../../../docs/modulos/M06-mantenimiento-equipos/README.md) |
| Historias | HU07 |
| Puede importar de | common, catalogos (D08 §4.1) |
| Tablas | Las de sus historias en [diseno-por-historia.md](../../../docs/trazabilidad/diseno-por-historia.md) y [entidad-relacion.md](../../../docs/diagramas/entidad-relacion.md); se crean con la skill `modelos-desde-er` |

## Casos de uso

| Caso de uso | Nombre |
|---|---|
| [CU-07.1](../../../docs/modulos/M06-mantenimiento-equipos/casos-de-uso/CU-07.1-reportar-la-falla-de-un-equipo.md) | Reportar la falla de un equipo |
| [CU-07.2](../../../docs/modulos/M06-mantenimiento-equipos/casos-de-uso/CU-07.2-seguir-los-estados-de-la-orden-de-mantenimiento.md) | Seguir los estados de la orden de mantenimiento |
| [CU-07.3](../../../docs/modulos/M06-mantenimiento-equipos/casos-de-uso/CU-07.3-registrar-quien-traslada-entrega-o-recoge-un-equip.md) | Registrar quién traslada, entrega o recoge un equipo |
| [CU-07.4](../../../docs/modulos/M06-mantenimiento-equipos/casos-de-uso/CU-07.4-incluir-equipos-en-los-despachos.md) | Incluir equipos en los despachos |
| [CU-07.5](../../../docs/modulos/M06-mantenimiento-equipos/casos-de-uso/CU-07.5-registrar-talleres.md) | Registrar talleres |
| [CU-07.6](../../../docs/modulos/M06-mantenimiento-equipos/casos-de-uso/CU-07.6-dar-de-baja-un-equipo-sin-reparacion.md) | Dar de baja un equipo sin reparación |
| [CU-07.7](../../../docs/modulos/M06-mantenimiento-equipos/casos-de-uso/CU-07.7-medir-los-tiempos-de-mantenimiento.md) | Medir los tiempos de mantenimiento |
| [CU-07.8](../../../docs/modulos/M06-mantenimiento-equipos/casos-de-uso/CU-07.8-consultar-los-equipos-en-mantenimiento.md) | Consultar los equipos en mantenimiento |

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
