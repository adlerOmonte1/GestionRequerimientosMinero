# Módulo 1 · `cuentas`

| Campo | Valor |
|---|---|
| Carpeta del backend | `backend/apps/cuentas/` y lo de `common/` que estrena |
| Frontend | `core/`, `models/`, `shared/` y `features/auth` (W01, cambio de clave, W29), con la estructura de la tesis (ADR-21) |
| Casos de uso | CU-01.1 Iniciar sesión según el perfil · CU-01.2 Gestionar usuarios y perfiles · CU-01.3 Recuperar la contraseña (por el Administrador) |
| Ficha | [ficha de implementación de M01](../../modulos/M01-acceso-usuarios-catalogos/ficha-de-implementacion.md) |
| Ramas | `feat/backend/modulo-01-cuentas` (parte B) y `feat/frontend/modulo-01-cuentas` (parte F) |
| Estado | ✅ Parte B terminada y probada por el autor. ✅ Parte F terminada (17/12/2026), lista para que el autor la recorra |

## Parte B · Backend

> **19/12/2026 · ADR-20.** Durante el módulo 2 el backend de `cuentas` se rehízo al estilo de la tesis minera: modelos con `verbose_name`, vistas genéricas, servicios que reciben el usuario, permisos `Puede…` y fábricas en las pruebas. Las rutas, las respuestas y los mensajes no cambiaron; lo que sigue describe la primera versión. Detalle en [modulo-02-catalogos.md](modulo-02-catalogos.md).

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
| Vista | `views/sesion.py`, `views/usuarios.py` | Valida el formato con el serializer, llama a la función del servicio y responde. Nada más. En `sesion.py` también abre y cierra la cookie de sesión |
| Serializer | `serializers/` | Solo formato y tipos; ninguno acepta contraseña ni estado. El de lectura nunca incluye la contraseña |
| Permisos | `common/permisos.py` | `PermisoPorPerfil` (solo Administrador), `ClaveDefinitiva` (con clave temporal solo se cambia la clave) y `SesionConCookie` (401 sin sesión) |
| Caso de uso | `services/autenticacion.py` y `services/usuarios.py` | Dos archivos; cada operación es una función que valida, aplica y publica el evento en una transacción (ADR-19). `iniciar_sesion` es una sola función larga, leída de arriba abajo |
| Regla pura | `reglas/usuarios.py` | Nombre de usuario, clave temporal de 12 caracteres y regla del único Administrador. Sin base de datos. El bloqueo (5 fallos, 30 minutos) está dentro de `iniciar_sesion` |
| Repositorio | `repositories/` | Las únicas consultas a `Usuario` y `Rol`, con bloqueo de la fila al escribir |
| Modelo | `models/` | `Rol` y `Usuario` (paso B1) |

Y lo común que estrena `common/`, en módulos planos: `excepciones.py` (los cuatro errores de negocio) con `manejador_errores.py` (todas las respuestas de error tienen la misma forma), `eventos.py` (`EventoDominio`, `PublicadorEventos`), `reloj.py` (`HoraLima`, reemplazable en las pruebas), `permisos.py`, `red.py`, `serializadores.py` y `base_de_datos.py`.

### Criterios y sus pruebas (12 de 12)

| Criterio | Qué comprueba | Pruebas |
|---|---|---|
| CA1.1 | Credenciales válidas entran, con su perfil, y reinician los intentos | `test_iniciar_sesion`, `test_api_sesion` |
| CA1.2 | Clave incorrecta o usuario inexistente: mismo mensaje genérico | `test_iniciar_sesion`, `test_api_sesion` |
| CA1.3 | El quinto fallo bloquea 30 minutos; después entra de nuevo | `test_dominio`, `test_iniciar_sesion`, `test_api_sesion` |
| CA1.4 | El usuario desactivado no entra | `test_iniciar_sesion`, `test_gestionar_usuarios` |
| CA1.5 | La sesión vence a los 480 minutos de inactividad (401) | `test_api_sesion` |
| CA1.6 | Los otros perfiles reciben 403 en todas las rutas de usuarios | `test_api_usuarios` |
| CA2.1 | El Administrador crea un usuario activo que puede entrar | `test_gestionar_usuarios`, `test_api_usuarios` |
| CA2.2 | Nombre de usuario repetido, aunque cambien las mayúsculas, se impide | `test_gestionar_usuarios`, `test_api_usuarios` |
| CA2.3 | Desactivar impide ingresar y conserva al usuario | `test_gestionar_usuarios`, `test_api_usuarios` |
| CA2.4 | No existe la ruta para eliminar (405) | `test_api_usuarios` |
| CA2.5 | El único Administrador activo no se desactiva ni cambia de perfil | `test_dominio`, `test_gestionar_usuarios`, `test_api_usuarios` |
| CA3.4 | Restablecer genera clave temporal, desbloquea y exige cambiarla | `test_recuperar_la_contrasena`, `test_api_sesion`, `test_api_usuarios` |

### Verificado

- `make check` en verde: ruff (con complejidad máxima de 10), **94 pruebas** (73 nuevas) con 96 % de cobertura, ESLint, Prettier, Karma y el validador de documentación.
- Postman: la colección «01 · cuentas» corrió contra la API de Docker con Newman, dos veces seguidas: **37 solicitudes, 69 comprobaciones, 0 fallos**.
- OpenAPI: `spectacular --validate --fail-on-warn` sin avisos; las 10 rutas aparecen en `/api/docs/`.
- Dependencias entre apps: `cuentas` solo importa `common` (prueba del D08 §4.1 en verde).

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
| `feat(common): errores, eventos, reloj, permisos y manejador de errores` | B2: lo común de `common/` y su configuración |
| `feat(cuentas): reglas de sesion y usuarios con sus servicios (HU01 CA1.1 a CA3.4)` | B2: reglas, repositorios, servicios `autenticacion` y `usuarios` y sus pruebas |
| `feat(cuentas): API de sesion y usuarios con OpenAPI (HU01 CA1.1 a CA3.4)` | B3: serializers, vistas y rutas |
| `test(cuentas): coleccion de Postman 01 cuentas con 37 solicitudes` | B3: colección y entorno |
| `docs(plan): cierre del modulo 1-B, formato de respuestas y pendientes` | B4: esta hoja, API, pendientes y README |

## Parte F · Frontend

| Paso | Estado | Fecha |
|---|---|---|
| F1 · Acceso a la API | ✅ | 17/12/2026 |
| F2 · Pantallas | ✅ | 17/12/2026 |
| F3 · Recorrido | ✅ (1280, 768 y 360 px, contra la API de Docker) | 17/12/2026 |
| F4 · Validación y cierre | ✅ | 17/12/2026 |

### Cómo probarlo

1. Con `make up` en marcha, abre `http://localhost:4200`. Sin sesión te lleva a **W01 · Inicio de sesión**.
2. Entra con el Administrador de prueba (`admin.prueba`, con la clave `clave_admin` de `postman/entornos/local.postman_environment.json`).
3. Menú «Usuarios» → **W29**: crea un usuario (aparece su **clave temporal una sola vez**), edítalo, restablece su contraseña, desactívalo y actívalo.
4. Cierra sesión y entra con el usuario nuevo y su clave temporal: te lleva a **«Defina su contraseña»**; no puedes ir a otra parte hasta cambiarla.
5. Con ese usuario (Oficina o Unidad minera) intenta abrir `http://localhost:4200/usuarios`: te devuelve al inicio.
6. Prueba también a 360 px (teléfono) y 768 px (tableta).

### Qué hace cada pieza

| Carpeta | Archivo | Qué hace |
|---|---|---|
| `core/data/` | `crud-service-base.ts` | `CrudServiceBase<T>`: listar paginado, crear, modificar y acciones POST con nombre. No existe `eliminar` (RN19) |
| | `modelos-api.ts`, `errores-formulario.ts` | Formas de la API (`Pagina`, `ErrorApi`) y utilidades para poner el error del servidor junto al campo |
| | `conexion.service.ts` | Sabe si hay red; alimenta la franja «Sin conexión» |
| `core/interceptors/` | `credenciales`, `errores`, `conexion` | Cookie y token CSRF en cada petición; avisos de 401, 403, 409 y 5xx; detección de falta de red |
| `core/auth/` | `auth.service.ts` | Quién tiene la sesión: iniciar, cerrar, consultar, cambiar la clave. Único que habla con `/sesion/` |
| | `sesion.guard.ts`, `perfil.guard.ts` | Ayuda de navegación: sin sesión a `/acceso`; con clave temporal a `/cambiar-clave`; perfil equivocado al inicio. El permiso real lo da la API (RNF11) |
| | `inicio-sesion/` (W01), `cambio-clave/` | Las dos pantallas de acceso |
| `core/layout/` | `armazon/`, `menu-por-perfil.ts` | Menú lateral (escritorio) y barra inferior (teléfono) por perfil; entradas apagadas para lo que aún no existe |
| | `inicio/` | Inicio **provisional**: lo reemplazan W02, W03 y W04 en sus módulos |
| `shared/` | `fechaLima`, `etiqueta-estado`, `estado-vacio`, `franja-conexion`, `tabla-paginada`, `dialogo-confirmacion` | Piezas que usarán todos los features; se crearon porque W29 las necesita |
| `features/catalogos-usuarios/` | `data-access/` | `UsuariosApiService`: el único lugar del feature que habla con `/usuarios/` |
| | `reglas/` | Textos y formatos de presentación, sin Angular |
| | `pages/usuarios/` | W29: coordina la API, los diálogos y la tabla |
| | `ui/formulario-usuario/`, `ui/dialogo-clave-temporal/` | Formulario de alta y edición; diálogo de la clave temporal |

### Criterios visibles en pantalla

| Criterio | Dónde se ve |
|---|---|
| CA1.1 | W01 entra y el menú es el de su perfil |
| CA1.2 | W01 muestra «Usuario o contraseña incorrectos.» sin decir cuál falló |
| CA1.3 | W01 informa «Le quedan N intentos» desde el tercer fallo y avisa el bloqueo |
| CA1.4 | W01 muestra «Su cuenta está desactivada» |
| CA1.5 | Sesión vencida: aviso y vuelta a W01 |
| CA1.6 | Rutas de Administrador vedadas a otros perfiles (guard y 403 de la API) |
| CA2.1 a CA2.4 | W29: Nuevo usuario, nombre repetido junto al campo, Desactivar y Activar; no hay botón de eliminar |
| CA2.5 | W29 muestra el motivo si se intenta desactivar al único Administrador |
| CA3.4 | Clave temporal una sola vez; cambio obligatorio antes de seguir |

### Verificado

- `make check` en verde: ruff, **94 pruebas** del backend, ESLint (con las reglas de capas y de `HttpClient`), Prettier, **87 pruebas** del frontend (eran 9) y el validador de documentación.
- `ng build --configuration production` compila. Aviso: la carga inicial pesa 540 kB (128 kB transferidos) contra el límite de aviso de 500 kB (el de error es 1 MB). No se tocó el presupuesto.
- **Recorrido real** en el navegador contra la API de Docker, a 1280, 768 y 360 px: inicio de sesión, armazón por perfil, W29, crear usuario, clave temporal, cambio obligatorio, cierre de sesión y guard de perfil.

### Lo que encontró el recorrido y se corrigió

| Hallazgo | Corrección |
|---|---|
| El inicio de sesión daba 403 de CSRF desde `localhost:4200`: el servidor de Angular reenvía con otro `Host` y Django rechazaba el `Origin` | `CSRF_TRUSTED_ORIGINS` solo en `config/settings/development.py` (cambio del backend) |
| El armazón no se dibujaba: `track grupo.titulo ?? 'x'` rompe el compilador de Angular 17.3 | `track $index` |
| A 360 y 768 px la tabla de usuarios se cortaba y se perdían las acciones | Hasta 1100 px cada fila es una tarjeta con sus etiquetas |

Queda una molestia menor sin corregir: si se achica la ventana con el menú abierto, el cajón queda a medias hasta recargar. En un teléfono real no ocurre (nace ya en el modo correcto).

### Decisiones que tomé y conviene que revises

| N.º | Decisión | Por qué |
|---|---|---|
| 1 | Las interfaces TypeScript se escribieron **a mano** (`modelos-api.ts`, `sesion.modelos.ts`, `usuarios.modelos.ts`) | El D06 §8.3 las quiere generadas del OpenAPI, pero ningún generador está en `tecnologias.md` y no agrego dependencias sin preguntar (P-04) |
| 2 | «Le quedan N intentos» se cuenta en el navegador, por usuario | El servidor no dice cuántos intentos van, para no revelar si el usuario existe (CA1.2); si el servidor llevara otra cuenta (otro equipo), el número puede diferir (P-05) |
| 3 | «¿Olvidó su contraseña?» es un texto («Pida al Administrador que la restablezca»), no un enlace | ADR-18: sin correo ni recuperación por enlace |
| 4 | W01 sin usuarios de demostración ni «Restablecer datos» | D05 H08: eran del prototipo |
| 5 | W29 sin buscador ni filtros, igual que el prototipo | La API ya filtra por `rol`, `is_active` y `q`; se agregan si los pides |
| 6 | Inicio provisional y menú con entradas apagadas | Mina y Oficina no tienen aún ninguna pantalla propia; así no hay enlaces que lleven a 404 |
| 7 | Se creó `app-dialogo-confirmacion` en `shared/`, que no estaba en la lista de `interfaces-frontend.md` | Desactivar y restablecer necesitan confirmar con su consecuencia (D05 §8.6); ya quedó anotado en el documento |

### Pendientes que dejó este paso

En [docs/pendientes.md](../../pendientes.md): **P-04** (generar las interfaces del OpenAPI), **P-05** (intentos restantes desde el servidor) y **P-06** (presupuesto de la carga inicial).

### Commits

| Commit | Contenido |
|---|---|
| `fix(config): origen de confianza para el CSRF del servidor de Angular en desarrollo` | `development.py` |
| `feat(core): acceso a la API, sesion, guards e interceptores del frontend (HU01)` | F1: `core/data`, `core/auth`, `core/interceptors` y sus pruebas |
| `feat(shared): fecha de Lima, tabla paginada, etiqueta de estado y dialogos` | F2: lo compartido |
| `feat(core): armazon con menu por perfil, inicio de sesion y cambio de clave (HU01 CA1.1 a CA3.4)` | F2: W01, cambio obligatorio, armazón, rutas |
| `feat(catalogos-usuarios): pantalla de usuarios W29 (HU01 CA2.1 a CA2.5, CA3.4)` | F2: el feature |
| `docs(plan): cierre del modulo 1-F, decisiones y pendientes` | F4: documentación |

## Refactor de legibilidad (18/12/2026)

Al revisar el módulo contra las skills se vio que `codigo-legible`, las dos de SOLID, `pruebas-desde-criterios` y `eventos-auditoria-notificaciones` no se habían leído completas antes de escribir. Se corrigió todo el módulo (backend y frontend) y se agregó una comprobación mecánica.

| Qué cambió | Dónde |
|---|---|
| Casos de uso con bloques numerados, trazabilidad `HU · CU · RF · CA`, ejemplos con valores y pasos privados; base común `CasoDeUsoDeUsuarios`; `Reloj` como contrato | `services/`, `core/utilidades/hora.py` |
| Nombres que dicen qué hacen (`tiene_bloqueo_vigente`, `hay_usuario_con_username`, `buscar_rol_por_nombre`, `crear_usuario`…) | `domain/`, `repositories/` |
| Vistas con 3 líneas de lógica: `leer_cuerpo`, `CsrfObligatorio`, sin `get_object()` (un id que no existe responde 404) | `views/`, `core/permisos/`, `core/utilidades/serializadores.py` |
| `manejar_errores` partido en pasos | `core/errores/manejador.py` |
| Cada prueba de criterio lleva el texto del criterio como docstring; una prueba por caso de uso (`test_usuarios.py` pasó a `test_gestionar_usuarios.py` y `test_recuperar_la_contrasena.py`); prueba nueva: un alta rechazada no deja usuario ni evento (CG6) | `tests/` |
| `UsuarioEditado` y `UsuarioActivado` documentados en el diagrama de secuencia CU-01.2 | `docs/modulos/M01-…/diagramas/secuencia/` |
| Plantillas sin cálculos (cada texto y decisión con nombre en el `.ts`), métodos con nombre de acción (`enviarCredenciales`, `abrirFormularioDeEdicion`…), `AuthService` sin `map` ni `tap` de más, la página cancela el pedido anterior al pedir otro | `frontend/src/app/` |
| El aviso «Las contraseñas no coinciden» ahora sí se muestra (antes estaba dentro de un campo válido, así que nunca salía) | `cambio-clave` |
| `make legibilidad` (`scripts/dev/validar_legibilidad.py`) en `make check` | `Makefile`, `scripts/dev/` |
| Las skills se conectan a Claude Code por `.claude/skills` | raíz |

**Verificado el 18/12/2026:** backend, 98 pruebas en verde (PostgreSQL temporal local, sin Docker), `ruff check` y `ruff format` sin avisos; `make legibilidad` con 0 problemas. **Sin verificar** (se pidió no usar Docker ni Prettier y `frontend/node_modules` del equipo está incompleto): Karma, ESLint, Prettier y la compilación de Angular. Antes de integrar: `make check` y `npm run format`.

## Reestructuración al estilo de `accounts` (19/12/2026, ADR-19)

El autor leyó mejor el módulo `accounts` de su tesis que el módulo `cuentas` refactorizado, así que se llevó `cuentas` a esa forma. La API, las rutas, los eventos y los mensajes no cambiaron.

| Qué cambió | Dónde |
|---|---|
| 10 archivos de servicios con una clase por caso de uso, dataclasses de entrada y salida y la base `CasoDeUsoDeUsuarios` pasan a **2 archivos de funciones**: `autenticacion.py` (`iniciar_sesion`, una función larga y lineal, con el bloqueo adentro) y `usuarios.py` (`crear_usuario`, `editar_usuario`, `desactivar_usuario`, `activar_usuario`, `restablecer_clave`, `cambiar_clave`) | `services/` |
| `domain/` pasa a `reglas/` (también en cada feature del frontend); `PoliticaDeBloqueo` desaparece y su regla vive en `iniciar_sesion` | `reglas/`, `frontend/src/app/features/*/reglas/` |
| `core/` pasa a `common/` con módulos planos, como en la tesis. Se retiran `CasoDeUso`, `RepositorioBase` y las carpetas vacías `estados/` y `codigos/` (se crean al necesitarlas). La app conserva la etiqueta `core` para no tocar el historial de migraciones | `backend/common/` |
| Repositorios como clases de métodos estáticos; `bloquear(id)` reemplaza a la lectura del usuario por el servicio | `repositories/` |
| Vistas: hasta 5 líneas de lógica por acción (antes 3) | `views/` |
| Pruebas por servicio: `test_autenticacion.py`, `test_usuarios.py`, `test_reglas.py` (antes por caso de uso) | `tests/` |
| `make legibilidad` ya no exige 30 líneas en `services/` y pide en cambio HU o CU en cada función; el límite de vistas sube a 5 | `scripts/dev/validar_legibilidad.py` |

**Verificado el 19/12/2026:** backend, 94 pruebas en verde con PostgreSQL temporal local (sin la carpeta `apps/accounts` de la tesis, que el test de dependencias detecta como app desconocida); `ruff check` y `ruff format` sin avisos; `makemigrations --check` sin cambios; `make legibilidad` y `validar_docs.py` con 0 problemas. **Sin verificar:** Karma, ESLint, Prettier y la compilación de Angular (sin Docker y con `frontend/node_modules` incompleto); la colección de Postman contra la API real.

## Frontend rehecho al estilo de la tesis minera (21/12/2026, ADR-21)

El autor pidió que el frontend se pareciera lo más posible al de su tesis (`LogisticaMineraFront/frontend`), con la misma estructura, el mismo código y el mismo sistema de estilos. Las rutas, las respuestas de la API y los textos de las pantallas no cambian.

| Antes | Ahora (como la tesis) |
|---|---|
| `core/auth` (servicio, guards, pantallas de inicio de sesión y cambio de clave) | `core/sesion/` (`SesionApiService`, `SesionService`, `AutenticacionService`, interceptor de credenciales) y `core/guards/`; las pantallas pasan a `features/auth/pages/` |
| `core/data` con `CrudServiceBase<T>` y `modelos-api.ts` | Servicios por recurso en `data-access/` y los tipos en `models/` |
| `core/interceptors` | `core/errores/` (traduce todo a `ErrorApi`), `core/http/` (dirección de la API, corte a los 30 s) y `core/sesion/credenciales.interceptor.ts` |
| `core/layout` con `menu-por-perfil.ts` y entradas apagadas | Armazón de la tesis (menú lateral, menú del usuario, barra inferior, franja de conexión), menú que sale de la matriz de permisos y páginas «Esta pantalla se construye en el módulo N» |
| `shared/ui` (tabla paginada, etiqueta de estado…) | `shared/components/` de la tesis (marco de listado, insignia de estado, acciones de una fila, encabezado, aviso de error, filtros, control segmentado, selector de periodo, visor de imágenes), `shared/formularios`, `shared/listados`, `shared/dialogos`, `shared/pipes` y `shared/utils` |
| `features/catalogos-usuarios` | `features/auth` (W01, cambio de clave, W29) y `features/catalogos` vacía para W30 y W31 |
| `styles/_variables.scss` y Roboto de Google Fonts | `src/styles/` de la tesis completo, con las fuentes alojadas en `src/assets/fuentes/` (Barlow y Material Icons) y las cuatro correcciones de contraste del D05 §10 |
| Reglas de ESLint propias | Las de la tesis, con las fronteras entre nuestras features |

### Qué hay en cada carpeta nueva

| Carpeta | Qué hace |
|---|---|
| `core/autorizacion/` | `permisos.ts`: qué perfil puede cada operación (sale del menú del D05 §5.1); `AutorizacionService.puede()` y `*appSiPuede` |
| `core/sesion/` | Iniciar (pide el token CSRF y envía las credenciales), recuperar la sesión al abrir la aplicación, cerrar y expirar; la cookie y el token CSRF en cada petición |
| `core/errores/` | Todo error de la API pasa a `ErrorApi` con el mensaje literal y el campo; 401 vuelve al inicio de sesión, 403 y 5xx avisan, la clave temporal lleva a cambiarla |
| `core/guards/` | Sesión, invitado (el inicio de sesión con sesión abierta), contraseña temporal y permiso por ruta |
| `core/layout/` | Armazón, menú, barra inferior, inicio provisional, «Sin acceso» y la página de pantallas pendientes |
| `models/` | `usuario.model.ts`, `rol.model.ts`, `pagina.model.ts`, `error-api.model.ts`: las formas de la API |
| `features/auth/` | `data-access/` (usuarios y propia cuenta), `pages/` (login, cambiar-clave, usuarios), `ui/` (tabla, formulario, diálogos de usuario, de clave temporal y de «¿Olvidó su contraseña?») y `reglas/intentos.ts` |
| `testing/` | Fábricas de datos para las pruebas |

### Verificado (21/12/2026)

Sin Docker ni instalar nada: en una copia temporal que usa los paquetes ya instalados de la tesis (las mismas versiones de Angular 17.3), con el service worker quitado solo en la copia porque la tesis no lo instala.

| Qué | Resultado |
|---|---|
| Pruebas (Karma, Chrome sin ventana) | 132 en verde |
| `ng lint` con las reglas de la tesis | Sin errores ni avisos |
| `ng build` de producción | Carga inicial de 373 kB (100 kB transferidos); antes 540 kB (P-06 resuelto) |
| `make legibilidad` | 0 problemas |
| Recorrido en el navegador contra la API | **No se hizo**: Docker está en pausa |

## PR

Backend: [backend-modulo-01-cuentas.md](pr/backend-modulo-01-cuentas.md). Frontend: [frontend-modulo-01-cuentas.md](pr/frontend-modulo-01-cuentas.md).
