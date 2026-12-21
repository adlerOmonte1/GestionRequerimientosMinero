---
name: modelos-desde-er
description: Escribe los modelos de Django y sus migraciones exactamente como el diseño de la base de datos (D07): mismos nombres de tabla y columna en el esquema `pedidos`, tipos, nulos, únicos, llaves foráneas, campo `version`, baja lógica, `usuario` y `rol` propios con el modelo de usuario de Django, y compara el resultado con los scripts SQL de referencia. Cubre la historia técnica HT02. Úsala cuando el usuario diga «crea los modelos», «migraciones», «HT02», «agrega la tabla…», «el modelo no coincide con la base», o al crear la primera tabla de una app.
---

# Modelos desde el diagrama entidad-relación (HT02)

| Fase | Entradas | Salida |
|---|---|---|
| Sprint 0 (HT02) y al empezar cada app | Tablas de la app | Modelos y migraciones iguales al D07, verificados |

## Meta

Que la base que crean las migraciones de Django sea **la misma** que la diseñada en el D07, y que los criterios de la HT02 se cumplan: convenciones en español y baja lógica (CA1), correlativos sin repetir (CA2), reinicio anual (CA3) y auditoría inalterable desde la aplicación (CA4).

## Cuándo usarla

- Al crear los modelos de una app.
- Al agregar o cambiar una columna (antes, `actualizar-docs` cambia el SQL).

## Fuentes de verdad

| Qué | Dónde |
|---|---|
| Tablas, columnas, llaves y relaciones | `docs/diagramas/entidad-relacion.md` (generado del SQL) |
| Detalle, comentarios y razones | `docs/expediente/D07-diseno-base-datos.md` |
| DDL de referencia | `docs/arquitectura/base-de-datos/scripts-sql/02_tablas.sql` |
| Funciones, disparadores, índices, permisos | `03_funciones_y_disparadores.sql`, `04_indices.sql`, `05_permisos.sql` |
| Datos iniciales y pruebas P01–P23 | `06_datos_iniciales.sql`, `07_pruebas.sql` |
| Decisiones de datos | `docs/arquitectura/base-de-datos/README.md` (D06 §9) |
| Criterios de la HT02 | `docs/plan-de-trabajo/historias-tecnicas.md` |

## Procedimiento

1. **Lista las tablas de la app** en el grupo correspondiente de `docs/diagramas/entidad-relacion.md`.
2. **Un archivo por tabla** en `apps/<app>/models/`, exportados en `models/__init__.py`, con el estilo de la tesis minera (ADR-20): todos los campos a la vista, sin clase base abstracta; `verbose_name` en cada campo y en `Meta` (con `verbose_name_plural`); las opciones como constantes de la clase (`PROPIO = "PROPIO"`, `TITULARIDADES = [(PROPIO, "Propio"), …]`). No se copia el comentario del D07 en `db_comment`. Dentro de `Meta` las constantes de la clase no se ven: los `CheckConstraint` llevan los valores como texto.
3. **Mapea cada columna** del `CREATE TABLE` de `02_tablas.sql`:

   | SQL | Django |
   |---|---|
   | `bigint` PK identidad | el `id` automático (`default_auto_field = BigAutoField`) |
   | `DEFAULT now()` | `db_default=Now()` (`django.db.models.functions.Now`) |
   | `DEFAULT true/0` | `default=…` y `db_default=…` |
   | `varchar(n)` | `CharField(max_length=n)` |
   | `text` | `TextField` |
   | `numeric(p,s)` | `DecimalField(max_digits=p, decimal_places=s)` |
   | `timestamptz` | `DateTimeField` (con `USE_TZ = True`) |
   | `date` | `DateField` |
   | `boolean` | `BooleanField` |
   | `uuid` | `UUIDField` |
   | `jsonb` | `JSONField` |
   | `inet` | `GenericIPAddressField` |
   | `NULL` permitido | `null=True` (y `blank=True` solo si el formulario lo admite) |
   | FK `ON DELETE RESTRICT` | `ForeignKey(..., on_delete=models.PROTECT, related_name=…, verbose_name=…)`; si el D07 nombra su índice (`ix_…`), `db_index=False` y el índice en `Meta.indexes` |

4. **Nombres exactos:** `Meta.db_table = 'pedidos"."<tabla>'` o, si se usa `search_path`, `db_table = "<tabla>"`; `db_column` cuando el nombre de Django difiera. Elige una forma en la primera app y anótala en `docs/arquitectura/estructura/convenciones.md`.
5. **Restricciones:** cada `UNIQUE` y `CHECK` del SQL como `UniqueConstraint` y `CheckConstraint` con el mismo nombre (`uq_…`, `ck_…`). Los nombres únicos sin mayúsculas ni tildes (`ux_…`) usan `Normalizar("nombre")` de `apps/catalogos/models/normalizar.py`.
6. **Campo `version`** en `pedido`, `pedido_item`, `despacho` y `orden_mantenimiento` (RN22, ADR-08).
7. **Usuarios (ADR-18):** `usuario` y `rol` son tablas propias del esquema `pedidos`, en la app `cuentas`. `usuario` es el modelo de usuario de Django (`AUTH_USER_MODEL = "cuentas.Usuario"`, sobre `AbstractBaseUser` y `PermissionsMixin`) con los campos de `02_tablas.sql`. Ningún modelo apunta a tablas de otro sistema ni usa `managed = False`.
8. **Funciones y disparadores del D07** (`siguiente_correlativo`, `calcular_estado_pedido`, protección de la auditoría): en migraciones `RunSQL` copiadas de `03_funciones_y_disparadores.sql`, sin cambiar su lógica.
9. **Permisos:** los aplica `scripts/dev/aplicar_permisos.sh`, que corre `make migrate`; una tabla de solo inserción se agrega a su lista (`pedidos_app` sin `UPDATE` ni `DELETE`, HT02 CA4, RNF12). Sus disparadores van en la migración.
10. **Datos iniciales:** migración de datos con `06_datos_iniciales.sql` (catálogos del D03 §9.8, CU-01.4 CA4.1).
11. **Compara** la base de las migraciones con la del D07:

    ```bash
    scripts/db/comparar_con_d07.sh <tabla1>,<tabla2>
    ```

    Crea una base de referencia con los scripts del D07 y compara columnas, restricciones, índices y disparadores de esas tablas. Toda diferencia se corrige en el modelo o se documenta con `actualizar-docs`. Diferencias ya aceptadas (ADR-20): sin comentarios de tabla y columna, `statement_timestamp()` en lugar de `now()`, `chofer.dni` como `varchar(8)` y la forma en que PostgreSQL escribe algunos `CHECK` equivalentes. Si Docker no está disponible, se puede comparar igual en un PostgreSQL local creando las dos bases y usando `scripts/db/estructura_de_tablas.sql`.
12. **Pruebas:** corre `07_pruebas.sql` (P01–P23) contra la base de las migraciones, y escribe las pruebas de la HT02 (correlativo concurrente, reinicio anual, auditoría protegida).

## Reglas

- Ninguna tabla, columna, índice o restricción que no esté en el D07.
- Sin `on_delete=CASCADE`: nada se borra físicamente (RN19).
- Nombres en español y `snake_case`, igual que el SQL (D06 §9).
- Si cambia el SQL, se regenera el diagrama: `python3 scripts/docs/generar_er.py`.

## Lista de verificación

- [ ] Cada tabla de la app tiene su modelo con `db_table` correcto.
- [ ] Tipos, nulos, únicos, checks y FK iguales al SQL.
- [ ] `version` donde corresponde.
- [ ] Funciones, disparadores y permisos aplicados por migración.
- [ ] `diff` de esquemas vacío o documentado.
- [ ] P01–P23 y pruebas de la HT02 en verde.

## Skills relacionadas

- Antes: `crear-app-django`.
- Si el diseño cambia: `actualizar-docs` y `diagramas-mermaid`.
- Después: `maquina-estados`, `caso-de-uso-backend`.
