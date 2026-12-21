# apps/catalogos

| Campo | Valor |
|---|---|
| Módulo | [M01](../../../docs/modulos/M01-acceso-usuarios-catalogos/README.md) |
| Historias | HU01 |
| Puede importar de | common (D08 §4.1) |
| Vehículos y choferes | Viven aquí (decisión B8, 17/12/2026): `vehiculo`, `chofer` y `tipo_vehiculo`. Su registro es CU-05.1 (M04), que la Oficina hace en el momento desde el propio despacho (CA1.4) o desde W21 Vehículos. El historial por vehículo (CU-05.4) consulta los despachos y vive en `despachos` |
| Tablas | Las de sus historias en [diseno-por-historia.md](../../../docs/trazabilidad/diseno-por-historia.md) y [entidad-relacion.md](../../../docs/diagramas/entidad-relacion.md); se crean con la skill `modelos-desde-er` |

## Casos de uso

| Caso de uso | Nombre |
|---|---|
| [CU-01.4](../../../docs/modulos/M01-acceso-usuarios-catalogos/casos-de-uso/CU-01.4-gestionar-los-catalogos-base.md) | Gestionar los catálogos base |
| [CU-01.5](../../../docs/modulos/M01-acceso-usuarios-catalogos/casos-de-uso/CU-01.5-alimentar-el-catalogo-de-items-con-el-uso.md) | Alimentar el catálogo de ítems con el uso |
| [CU-01.6](../../../docs/modulos/M01-acceso-usuarios-catalogos/casos-de-uso/CU-01.6-configurar-los-parametros-de-operacion.md) | Configurar los parámetros de operación |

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
