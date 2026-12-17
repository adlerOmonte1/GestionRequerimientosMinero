# Módulo 1 · `cuentas`

| Campo | Valor |
|---|---|
| Carpeta del backend | `backend/apps/cuentas/` y lo de `core/` que estrena |
| Frontend | `core/` (armazón, sesión, interceptores), `features/catalogos-usuarios` (W29) |
| Casos de uso | CU-01.1 Iniciar sesión según el perfil · CU-01.2 Gestionar usuarios y perfiles · CU-01.3 Recuperar la contraseña (por el Administrador) |
| Ficha | [ficha de implementación de M01](../../modulos/M01-acceso-usuarios-catalogos/ficha-de-implementacion.md) |
| Ramas | `feat/backend/modulo-01-cuentas` (parte B) y `feat/frontend/modulo-01-cuentas` (parte F) |
| Estado | ✅ Parte B terminada (17/12/2026), lista para que el autor la pruebe en Postman. Sigue la parte F |

## Parte B · Backend

| Paso | Estado | Fecha |
|---|---|---|
| B0 · Preparación | ✅ Ficha aprobada | 17/12/2026 |
| B1 · Datos | ✅ | 17/12/2026 |
| B2 · Reglas | ✅ | 17/12/2026 |
| B3 · API y Postman | ✅ | 17/12/2026 |
| B4 · Validación | ✅ | 17/12/2026 |

### Cómo probarlo

1. Con `make up` en marcha, crea el Administrador (una sola vez por base de datos); los comandos están en [postman/README.md](../../../postman/README.md).
2. Importa en Postman `postman/consmin-pedidos.postman_collection.json` y `postman/entornos/local.postman_environment.json`.
3. Ejecuta la carpeta «01 · cuentas» con el Runner, en orden: 37 solicitudes. Cada una lleva el nombre del criterio que prueba, por ejemplo «HU01 · CA1.3 · Intento fallido 3 de 5 -> 400».
4. La documentación interactiva de la API está en `http://localhost:8000/api/docs/`.

### Qué hace cada capa

El camino de una petición, de la ruta a la base de datos:

| Capa | Archivo | Qué hace |
|---|---|---|
| Ruta | `apps/cuentas/urls.py` | Registra `/api/v1/sesion/…` y `/api/v1/usuarios/…` |
| Vista | `views/sesion.py`, `views/usuarios.py` | Valida el formato con el serializer, llama al caso de uso y responde. Nada más. En `sesion.py` también abre y cierra la cookie de sesión |
| Serializer | `serializers/` | Solo formato y tipos; ninguno acepta contraseña ni estado. El de lectura nunca incluye la contraseña |
| Permisos | `core/permisos/` | `PermisoPorPerfil` (solo Administrador), `ClaveDefinitiva` (con clave temporal solo se cambia la clave) y `SesionConCookie` (401 sin sesión) |
| Caso de uso | `services/` | Una clase por operación; cada una hereda de `core/casos_de_uso/CasoDeUso`: valida, aplica, publica eventos, todo en una transacción |
| Regla pura | `domain/` | `PoliticaDeBloqueo` (5 fallos, 30 minutos), `clave_temporal` (12 caracteres) y `reglas_de_usuario` (nombre de usuario, único Administrador). Sin base de datos |
| Repositorio | `repositories/` | Las únicas consultas a `Usuario` y `Rol`, con bloqueo de la fila al escribir |
| Modelo | `models/` | `Rol` y `Usuario` (paso B1) |

Y lo común que estrena `core/`: `CasoDeUso` (la plantilla), los cuatro errores de negocio con su `ManejadorErrores` (todas las respuestas de error tienen la misma forma), `EventoDominio` y `PublicadorEventos`, `RepositorioBase`, `HoraLima` (reloj que se puede reemplazar en las pruebas) y los tres permisos.

### Criterios y sus pruebas (12 de 12)

| Criterio | Qué comprueba | Pruebas |
|---|---|---|
| CA1.1 | Credenciales válidas entran, con su perfil, y reinician los intentos | `test_iniciar_sesion`, `test_api_sesion` |
| CA1.2 | Clave incorrecta o usuario inexistente: mismo mensaje genérico | `test_iniciar_sesion`, `test_api_sesion` |
| CA1.3 | El quinto fallo bloquea 30 minutos; después entra de nuevo | `test_dominio`, `test_iniciar_sesion`, `test_api_sesion` |
| CA1.4 | El usuario desactivado no entra | `test_iniciar_sesion`, `test_usuarios` |
| CA1.5 | La sesión vence a los 480 minutos de inactividad (401) | `test_api_sesion` |
| CA1.6 | Los otros perfiles reciben 403 en todas las rutas de usuarios | `test_api_usuarios` |
| CA2.1 | El Administrador crea un usuario activo que puede entrar | `test_usuarios`, `test_api_usuarios` |
| CA2.2 | Nombre de usuario repetido, aunque cambien las mayúsculas, se impide | `test_usuarios`, `test_api_usuarios` |
| CA2.3 | Desactivar impide ingresar y conserva al usuario | `test_usuarios`, `test_api_usuarios` |
| CA2.4 | No existe la ruta para eliminar (405) | `test_api_usuarios` |
| CA2.5 | El único Administrador activo no se desactiva ni cambia de perfil | `test_dominio`, `test_usuarios`, `test_api_usuarios` |
| CA3.4 | Restablecer genera clave temporal, desbloquea y exige cambiarla | `test_usuarios`, `test_api_sesion`, `test_api_usuarios` |

### Verificado

- `make check` en verde: ruff (con complejidad máxima de 10), **94 pruebas** (73 nuevas) con 96 % de cobertura, ESLint, Prettier, Karma y el validador de documentación.
- Postman: la colección «01 · cuentas» corrió contra la API de Docker con Newman, dos veces seguidas: **37 solicitudes, 69 comprobaciones, 0 fallos**.
- OpenAPI: `spectacular --validate --fail-on-warn` sin avisos; las 10 rutas aparecen en `/api/docs/`.
- Dependencias entre apps: `cuentas` solo importa `core` (prueba del D08 §4.1 en verde).

### Decisiones que tomé y conviene que revises

| N.º | Decisión | Por qué |
|---|---|---|
| 1 | **El Administrador no elige la contraseña:** `POST /usuarios/` genera una temporal de 12 caracteres, la devuelve una sola vez y el usuario debe cambiarla al ingresar | El D08 dice «clave cifrada» sin decir quién la define; así se cumple RF04 («sin poder visualizarla») y CA2.1 («puede iniciar sesión») |
| 2 | Un usuario desactivado solo ve «cuenta desactivada» si la contraseña era correcta; con una incorrecta recibe el mensaje genérico | No revelar qué usuarios existen (CA1.2) |
| 3 | Los intentos con un usuario que no existe no cuentan para ningún bloqueo | No hay cuenta que bloquear. Su auditoría queda como pendiente P-03 |
| 4 | Restablecer la clave también desbloquea la cuenta | Es el «desbloqueo por el Administrador» de la ficha (D5) |
| 5 | Desactivar a un usuario cierra sus sesiones abiertas; restablecer su clave también | Django invalida la sesión cuando cambia la contraseña o el usuario deja de estar activo |
| 6 | No hay `GET /usuarios/{id}/` | No está en la tabla de rutas del D08 |
| 7 | Cerrar sesión no genera evento de auditoría | El D08 solo audita inicios correctos y fallidos (CA1.4 de CU-09.1) |

### Pendientes que dejó este paso

Están en [docs/pendientes.md](../../pendientes.md), sección «Pendientes que quedaron marcados en el código»:

- **P-01:** los 5 intentos, los 30 minutos y los 480 de sesión están fijos hasta el módulo 2.
- **P-02:** la IP de la auditoría, detrás del proxy, en el despliegue.
- **P-03:** cómo guarda auditoría un intento con usuario inexistente (módulo 3).

### Eventos que publica (los guardará el módulo 3)

`InicioSesion`, `InicioSesionFallido`, `UsuarioCreado`, `UsuarioEditado`, `UsuarioDesactivado`, `UsuarioActivado`, `ClaveRestablecida` y `ClaveCambiada`. Ninguno lleva contraseñas, ni cifradas.

### Commits

| Commit | Contenido |
|---|---|
| `docs(plan): plan por modulo completo, parte B y parte F, con carpeta de avance` | Plan, avance, skill, AGENTS y referencias |
| `feat(cuentas): modelos Usuario y Rol iguales al D07 (HU01 CA2.2, RF02)` | B1: modelos, migraciones y pruebas |
| `chore(db): comparar el esquema con el D07 y aplicar permisos por tabla` | B1: scripts y `Makefile` |
| `feat(core): plantilla de casos de uso, errores, eventos, permisos y repositorio base` | B2: lo común de `core/` y su configuración |
| `feat(cuentas): reglas de sesion y usuarios con sus casos de uso (HU01 CA1.1 a CA3.4)` | B2: dominio, repositorios, servicios y sus pruebas |
| `feat(cuentas): API de sesion y usuarios con OpenAPI (HU01 CA1.1 a CA3.4)` | B3: serializers, vistas y rutas |
| `test(cuentas): coleccion de Postman 01 cuentas con 37 solicitudes` | B3: colección y entorno |
| `docs(plan): cierre del modulo 1-B, formato de respuestas y pendientes` | B4: esta hoja, API, pendientes y README |

## Parte F · Frontend

| Paso | Estado | Fecha |
|---|---|---|
| F1 · Acceso a la API | ⚪ | — |
| F2 · Pantallas | ⚪ | — |
| F3 · Recorrido | ⚪ | — |
| F4 · Validación y cierre | ⚪ | — |

## PR

Backend: `pr/backend-modulo-01-cuentas.md`, al cerrar B4. Frontend: `pr/frontend-modulo-01-cuentas.md`, al cerrar F4.
