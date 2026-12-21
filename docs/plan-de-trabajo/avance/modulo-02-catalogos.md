# Módulo 2 · `catalogos`

| Campo | Valor |
|---|---|
| Carpeta del backend | `backend/apps/catalogos/`; además, `cuentas` y `common` pasan al estilo de la tesis minera (ADR-20) |
| Frontend | `features/catalogos-usuarios`: W30 Catálogos y W31 Parámetros (parte 2-F, no se hace ahora) |
| Casos de uso | CU-01.4 Gestionar los catálogos base · CU-01.5 Alimentar el catálogo de ítems con el uso (CA5.3 y la base de CA5.1 y CA5.2) · CU-01.6 Configurar los parámetros de operación · CU-05.1 Registrar vehículos con su conductor habitual (CA1.1 a CA1.3; decisión B8) · CU-07.5 Registrar talleres (CA5.1 y CA5.3; decisión de la sección «Decisiones») |
| Ficha | Aprobada el 17/12/2026 en la [ficha de M01](../../modulos/M01-acceso-usuarios-catalogos/ficha-de-implementacion.md) para CU-01.4 a CU-01.6; CU-05.1 y CU-07.5 se agregaron por el plan por módulo y se explican aquí |
| Ramas | `feat/backend/modulo-02-catalogos` (parte B) y `feat/frontend/modulo-02-catalogos` (parte F) |
| Estado | 🟡 Parte B hecha (19/12/2026), falta que el autor la pruebe en Postman y la revise |

## Parte B · Backend

| Paso | Estado | Fecha |
|---|---|---|
| B0 · Preparación | ✅ Esta ficha | 19/12/2026 |
| B1 · Datos | ✅ 11 tablas, función `pedidos.normalizar` y valores iniciales | 19/12/2026 |
| B2 · Reglas | ✅ Pruebas y servicios | 19/12/2026 |
| B3 · API y Postman | ✅ 10 rutas; carpeta «02 · catalogos» (40 solicitudes) | 19/12/2026 |
| B4 · Validación | 🟡 Pruebas, ruff y legibilidad en verde; falta Postman contra Docker | 19/12/2026 |

### Rehecho al estilo de la tesis minera (ADR-20)

El autor revisó la primera versión y pidió que el backend se pareciera mucho al de la tesis minera. Se rehicieron `cuentas`, `catalogos` y `common` sin cambiar ninguna ruta, cuerpo, respuesta ni mensaje de la API:

| Antes | Ahora (como la tesis) |
|---|---|
| Clase base `RegistroConBajaLogica` y ayudas `clave_primaria()` y `ahora_en_la_base()` | Cada modelo declara todos sus campos (`activo`, `fecha_creacion`…), con `verbose_name` |
| Comentario del D07 en cada columna (`db_comment`) | `verbose_name`; la base ya no guarda los comentarios |
| `TextChoices` (`Rol.Nombre.OFICINA`) | Constantes de la clase (`Rol.OFICINA`, `Vehiculo.TITULARIDADES`) |
| Un registro genérico de catálogos por ruta y un solo `ViewSet` | `CatalogoViewSet` base y una subclase de tres líneas por catálogo |
| Servicios que reciben el id y bloquean la fila; repositorios que guardan | Servicios que reciben el objeto resuelto por la vista; repositorios de solo lectura |
| Carpeta `reglas/` | `services/validadores.py` y `services/_eventos.py` |
| `PermisoPorPerfil` con atributos en la vista | Una clase por operación: `PuedeGestionarCatalogos`, `PuedeRegistrarVehiculos`… |
| `common/base_de_datos.py`, `common/serializadores.py`, `common/parametros.py` | Retirados |
| Usuarios de prueba con una función | Fábricas de factory-boy y clientes `api` y `api_como` |

### Qué hay en cada archivo nuevo

| Archivo | Qué hace |
|---|---|
| `models/<tabla>.py` (11) | Una tabla del D07 cada uno, con sus restricciones e índices por nombre |
| `models/normalizar.py` | `Normalizar("nombre")`: la función `pedidos.normalizar` del D07 para comparar sin mayúsculas ni tildes |
| `migrations/0001_tablas_del_catalogo.py` | Extensiones `unaccent` y `pg_trgm` si faltan, la función `pedidos.normalizar`, las 11 tablas y el índice de búsqueda de ítems |
| `migrations/0002_valores_iniciales.py` | Copia literal del script 06: 33 unidades, 10 categorías, 8 motivos, 6 tipos de equipo, 4 tipos de vehículo, 4 frentes y 6 parámetros |
| `repositories/repositorios.py` | `RepositorioCatalogo` (vigentes, todos, existe_nombre, buscar) y un repositorio por tabla |
| `services/catalogos.py` | Agregar, editar, desactivar y activar, para los ocho catálogos |
| `services/items.py` | `incorporar_item`, que usará el registro del pedido (módulo 4) |
| `services/parametros.py` | `leer_parametro` y `configurar_parametro` |
| `services/vehiculos.py` | `registrar_vehiculo`: vehículo y conductor juntos |
| `services/validadores.py` | Nombre, placa, DNI y valor de parámetro |
| `services/_eventos.py` | Los eventos `CatalogoModificado` que se repiten |
| `serializers/` | Salida y alta de cada catálogo, de parámetros y de vehículos |
| `views/` | `CatalogoViewSet` y sus ocho subclases, `ParametroViewSet`, `VehiculoViewSet` |
| `permissions.py`, `filters.py`, `urls.py` | Qué permiso usa cada acción, `?buscar=` y `?placa=`, y las 10 rutas |
| `tests/` | `factories.py`, `test_validadores.py`, `test_servicios.py`, `test_api.py` |

### Cómo probarlo

1. `make migrate` aplica las migraciones nuevas: `catalogos/0001`, `0002` y `cuentas/0003` (esta solo quita los comentarios de columna).
2. En Postman ejecuta la carpeta «02 · catalogos» con el entorno `local`: 40 solicitudes en orden. Crea su propio usuario de Oficina y lo desactiva al final.
3. La documentación interactiva está en `http://localhost:8000/api/docs/`.

### Ficha del módulo

**Tablas (11):** `unidad_medida`, `categoria_item`, `item_catalogo`, `motivo_no_envio`, `frente_area`, `tipo_equipo`, `tipo_vehiculo`, `taller_externo`, `parametro_sistema`, `chofer`, `vehiculo`. Nombres únicos sin distinguir mayúsculas ni tildes con la función `pedidos.normalizar` y los índices `ux_*`. Datos iniciales del D03 §9.8 copiados del script 06 del D07.

**Rutas (`/api/v1/`):**

| Ruta | Función | Perfiles |
|---|---|---|
| `GET, POST /catalogos/{catalogo}/` · `PATCH /catalogos/{catalogo}/{id}/` | Listar (`?activo=`, `?buscar=`), agregar, editar | Todos leen; Administrador escribe (los talleres también los agrega la Oficina, decisión 1). Vigentes por defecto, `?incluir_inactivos=true`, `?buscar=` |
| `POST /catalogos/{catalogo}/{id}/desactivar/` · `…/activar/` | Baja lógica y su reverso | Administrador |
| `GET /catalogos/parametros/` · `PATCH /catalogos/parametros/{clave}/` | Parámetros de operación | Administrador |
| `GET, POST /vehiculos/` | Vehículos con su conductor habitual | Oficina |

`{catalogo}`: `unidades-medida`, `categorias-item`, `items`, `motivos-no-envio`, `frentes-area`, `tipos-equipo`, `tipos-vehiculo`, `talleres`.

**Servicios (`services/`):** `catalogos.py` (`crear_valor`, `actualizar_valor`, `desactivar_valor`, `activar_valor`), `items.py` (`incorporar_item`), `parametros.py` (`leer_parametro`, `configurar_parametro`) y `vehiculos.py` (`registrar_vehiculo`).

**Eventos que publica (los guardará el módulo 3):** `CatalogoModificado`, `ParametroModificado` (con valor anterior y nuevo) y `VehiculoRegistrado`.

### Criterios y su prueba

| Criterio | Qué se comprueba | Nivel |
|---|---|---|
| CU-01.4 CA4.1 | Los catálogos nacen con los valores del D03 §9.8 | Servicio, sobre la migración de datos |
| CU-01.4 CA4.2 | Agregar o desactivar se refleja en el listado sin alterar lo que ya lo usa | Servicio · API |
| CU-01.4 CA4.3 | Un valor repetido con otras mayúsculas, tildes o espacios se impide | Servicio · API · base (índice `ux_*`) |
| CU-01.4 CA4.4 | No existe la ruta para eliminar (405); solo se desactiva | API |
| CU-01.5 CA5.1 | `incorporar_item` agrega la descripción nueva (la usa `RegistrarPedido` en el módulo 4) | Servicio |
| CU-01.5 CA5.2 | La misma descripción con otra escritura no se duplica | Servicio |
| CU-01.5 CA5.3 | Un ítem desactivado deja de sugerirse y se puede reactivar | Servicio · API |
| CU-01.6 CA6.1 | El parámetro se lee de la tabla en cada uso (el plazo nuevo vale de inmediato) | Servicio |
| CU-01.6 CA6.2 | Vacío, cero o negativo se rechaza con un mensaje claro | Reglas · API |
| CU-01.6 CA6.3 | El cambio publica el evento con el valor anterior y el nuevo | Servicio |
| CU-05.1 CA1.1 | Se guarda el vehículo con su conductor y su clase sale del tipo | Servicio · API |
| CU-05.1 CA1.2 | La placa repetida, con otras mayúsculas, espacios o guiones, se impide | Reglas · Servicio · API |
| CU-05.1 CA1.3 | Un vehículo que no es propio exige propietario o empresa | Servicio · API |
| CU-07.5 CA5.1 | La Oficina registra un taller y queda disponible | API |
| CU-07.5 CA5.3 | Un nombre igual a uno existente se detecta antes de guardar | Servicio · API |
| RNF11 / CG1 | Cada ruta responde 401 sin sesión y 403 al perfil que no corresponde | API |

Quedan para otros módulos: CU-01.5 CA5.1 y CA5.2 dentro del pedido (módulo 4), CU-01.6 CA6.1 en las alertas (módulo 7), CU-05.1 CA1.4 y CA1.5 (módulo 8), CU-07.5 CA5.2 (módulo 7).

### Decisiones que tomé y conviene que revises

| N.º | Decisión | Por qué |
|---|---|---|
| 1 | **Los talleres también los puede agregar la Oficina** (`POST /catalogos/talleres/`); editar, desactivar y activar siguen siendo del Administrador | CU-07.5 CA5.1 dice «un usuario de oficina registra un taller», pero la tabla de rutas del D08 dice «Administrador escribe». Las dos son del expediente y no se contradicen si se permiten ambas |
| 2 | **CA5.3 de CU-07.5 («advierte la posible duplicidad antes de guardar») se cumple con el rechazo 400 «Ya existe un taller con ese nombre»** | El índice `ux_taller_externo_nombre` ya impide guardar un duplicado exacto (sin mayúsculas ni tildes). Una advertencia de nombres parecidos no está definida en el expediente |
| 3 | **La placa se guarda en mayúsculas y sin espacios ni guiones** (`abc-123` → `ABC123`), y solo con letras y números | CA1.2 la compara «con otras mayúsculas, espacios o guiones»; el D07 exige `placa = upper(placa)`. Que solo tenga letras y números es una suposición mía |
| 4 | **P-01 sigue pendiente.** `leer_parametro` ya lee la tabla en cada uso (CA6.1), pero `cuentas` sigue con los 5 intentos y los 30 minutos fijos | `cuentas` no puede importar `catalogos` (D08 §4.1). Hay que decidir si se permite esa dependencia o si la lectura pasa por `common`; está en `docs/pendientes.md` |
| 5 | El listado de catálogos devuelve solo lo vigente; `?incluir_inactivos=true` muestra también lo desactivado (como la tesis). `?buscar=` ignora mayúsculas y tildes | El formulario necesita los vigentes; la pantalla del Administrador, todos. `?buscar=` está en la tabla de rutas para ítems y se usa igual en todos |
| 6 | El Administrador también puede agregar un ítem a mano (`POST /catalogos/items/`) | `items` está en la lista de catálogos de la ruta genérica; la incorporación automática la hace el pedido (módulo 4) |
| 7 | Un parámetro se valida según su `tipo_dato`: entero y decimal, mayores que cero; texto, no vacío; booleano, `true` o `false` | CA6.2 pide rechazar vacío, cero o negativo; el tipo ya está en la tabla |
| 8 | No hay `GET /catalogos/{catalogo}/{id}/` ni `GET /vehiculos/{id}/` | No están en la tabla de rutas. El historial por vehículo es del módulo 8 |
| 9 | Si un parámetro cambia a un valor igual al que tenía, no se publica evento | No hay cambio que auditar (CA6.3 dice «un cambio de parámetro») |
| 10 | La placa admite de 3 a 10 letras o números una vez normalizada | El D07 la limita a 10; el mínimo de 3 es mío |
| 11 | El mensaje de nombre repetido es el mismo en los ocho catálogos: «Ya existe un valor con ese nombre en unidades de medida.» | Sale del nombre del catálogo (`verbose_name_plural`), sin un mensaje por catálogo |

### Diferencias con el D07 que quedan (ADR-20)

Sin efecto en el comportamiento: las tablas no llevan comentario; `fecha_creacion` usa `statement_timestamp()` en lugar de `now()`; `chofer.dni` es `varchar(8)` y no `char(8)`; PostgreSQL escribe `ck_chofer_dni` y `ck_rol_nombre` de otra forma equivalente. El resto (columnas, tipos, nulos, valores por defecto, restricciones e índices con su nombre) coincide: se comparó con una base creada con los scripts 00 y 02 a 06.

### Verificación

| Qué | Resultado |
|---|---|
| Pruebas del backend (PostgreSQL local temporal) | 191 pasan: 90 de `cuentas` y `common`, 101 de `catalogos` |
| `ruff check` y `ruff format --check` | Sin problemas |
| `makemigrations --check` | Sin cambios pendientes |
| `make legibilidad` | Sin problemas en el backend (queda uno previo del frontend: `app.component.html` de más de 120 líneas) |
| Esquema OpenAPI | Se genera sin errores ni avisos |
| Colección de Postman contra Docker | **No se corrió**: Docker está en pausa por pedido del autor |
