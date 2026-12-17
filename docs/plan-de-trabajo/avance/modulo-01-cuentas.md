# Módulo 1 · `cuentas`

| Campo | Valor |
|---|---|
| Carpeta del backend | `backend/apps/cuentas/` (y lo de `core/` que estrena) |
| Frontend | `core/` (armazón, sesión, interceptores), `features/catalogos-usuarios` (W29) |
| Casos de uso | CU-01.1 Iniciar sesión según el perfil · CU-01.2 Gestionar usuarios y perfiles · CU-01.3 Recuperar la contraseña (por el Administrador) |
| Ficha | [ficha de implementación de M01](../../modulos/M01-acceso-usuarios-catalogos/ficha-de-implementacion.md) |
| Ramas | `feat/backend/modulo-01-cuentas` (parte B) y `feat/frontend/modulo-01-cuentas` (parte F) |
| Estado | 🟡 Parte B en curso: B2 · Reglas |

## Parte B · Backend

| Paso | Estado | Fecha |
|---|---|---|
| B0 · Preparación | ✅ Ficha aprobada | 17/12/2026 |
| B1 · Datos | ✅ | 17/12/2026 |
| B2 · Reglas | 🟡 Sigue | — |
| B3 · API y Postman | ⚪ | — |
| B4 · Validación | ⚪ | — |

### B1 · Datos — terminado (17/12/2026)

**Hecho**

| Archivo | Qué hace |
|---|---|
| `backend/apps/cuentas/models/rol.py` | Tabla `rol`: los tres perfiles del RF02; la base rechaza otro valor (`ck_rol_nombre`) |
| `backend/apps/cuentas/models/usuario.py` | Tabla `usuario`, modelo de usuario de Django (`AUTH_USER_MODEL`), sin correo (ADR-18); `UsuarioManager` guarda el nombre en minúsculas y la contraseña cifrada |
| `backend/apps/cuentas/migrations/0001_initial.py` | Crea `rol` y `usuario` (generada por `makemigrations`) |
| `backend/apps/cuentas/migrations/0002_roles_iniciales.py` | Inserta los tres perfiles, copiados del script 06 del D07 |
| `backend/core/migrations/0001_esquema.py` | Crea el esquema `pedidos` si falta (base de pruebas) |
| `backend/core/utilidades/base_de_datos.py` | `clave_primaria()` y `ahora_en_la_base()`, comunes a todas las tablas |
| `scripts/db/comparar_con_d07.sh` y `estructura_de_tablas.sql` | Comparan la base de las migraciones con la de los scripts del D07 |
| `scripts/dev/aplicar_permisos.sh` | Permisos de `pedidos_app` sobre cada tabla que exista |

**Verificado**

- `scripts/db/comparar_con_d07.sh rol,usuario`: 48 líneas, sin diferencias.
- `make test`: 21 pruebas en verde, 7 de ellas de `cuentas` (HU01 CA2.2, RF02, RNF22).
- `make check` en verde: ruff, pytest, ESLint, Prettier, Karma y el validador de documentación.

**Commits**

| Commit | Contenido |
|---|---|
| `docs(plan): plan por modulo completo, parte B y parte F` | Plan, avance, skill, AGENTS y referencias |
| `docs(db): parametro bloqueo_duracion_min y referencias HU01 en los scripts del D07` | Scripts SQL del D07 |
| `feat(cuentas): modelos Usuario y Rol iguales al D07 (HU01 CA2.2, RF02)` | Modelos, migraciones y pruebas |
| `chore(db): comparar el esquema con el D07 y aplicar permisos por tabla` | Scripts y `Makefile` |

### B2 · Reglas — siguiente

Pruebas de CU-01.1 a CU-01.3 primero. Luego `core/` (`CasoDeUso`, errores de negocio, `HoraLima`, `EventoDominio`, `PublicadorEventos`, `RepositorioBase`), el repositorio de usuarios, `PoliticaDeBloqueo` y los casos de uso `IniciarSesion`, `CerrarSesion`, `CambiarClave`, `CrearUsuario`, `EditarUsuario`, `DesactivarUsuario`, `ActivarUsuario` y `RestablecerClavePorAdministrador`, con sus eventos publicados para el módulo 3.

## Parte F · Frontend

| Paso | Estado | Fecha |
|---|---|---|
| F1 · Acceso a la API | ⚪ | — |
| F2 · Pantallas | ⚪ | — |
| F3 · Recorrido | ⚪ | — |
| F4 · Validación y cierre | ⚪ | — |

## PR

Backend: `pr/backend-modulo-01-cuentas.md`, al cerrar B4. Frontend: `pr/frontend-modulo-01-cuentas.md`, al cerrar F4.
