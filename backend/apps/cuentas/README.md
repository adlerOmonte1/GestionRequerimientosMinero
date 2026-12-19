# apps/cuentas

| Campo | Valor |
|---|---|
| Módulo | [M01](../../../docs/modulos/M01-acceso-usuarios-catalogos/README.md) |
| Historias | HU01 |
| Puede importar de | common (D08 §4.1) |
| Tablas | Las de sus historias en [diseno-por-historia.md](../../../docs/trazabilidad/diseno-por-historia.md) y [entidad-relacion.md](../../../docs/diagramas/entidad-relacion.md); se crean con la skill `modelos-desde-er` |

## Casos de uso

| Caso de uso | Nombre |
|---|---|
| [CU-01.1](../../../docs/modulos/M01-acceso-usuarios-catalogos/casos-de-uso/CU-01.1-iniciar-sesion-segun-el-perfil.md) | Iniciar sesión según el perfil |
| [CU-01.2](../../../docs/modulos/M01-acceso-usuarios-catalogos/casos-de-uso/CU-01.2-gestionar-usuarios-y-perfiles.md) | Gestionar usuarios y perfiles |
| [CU-01.3](../../../docs/modulos/M01-acceso-usuarios-catalogos/casos-de-uso/CU-01.3-recuperar-la-contrasena.md) | Recuperar la contraseña |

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
