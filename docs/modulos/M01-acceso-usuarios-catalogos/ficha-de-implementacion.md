# M01 · Ficha de implementación (paso B0 de los módulos 1, 2 y 3)

Resultado de la preparación (paso B0) de los módulos de construcción 1 · `cuentas`, 2 · `catalogos` y 3 · `auditoria` ([plan por módulo](../../plan-de-trabajo/plan-de-desarrollo-por-modulo.md), skill `desarrollar-modulo`). **Aprobada por el usuario el 17/12/2026**, con las decisiones de la sección 1. La fase F1 parte de aquí.

> **Módulos de construcción (decisión del usuario, 17/12/2026).** Esta ficha cubre tres módulos, uno por carpeta, cada uno completo (backend y frontend) antes del siguiente: 1 · `cuentas` (CU-01.1 a CU-01.3), 2 · `catalogos` (CU-01.4 a CU-01.6) y 3 · `auditoria` (CU-09.1). Las tablas y el diseño de abajo no cambian, solo el orden en que se construyen. Plan: [plan por módulo](../../plan-de-trabajo/plan-de-desarrollo-por-modulo.md); avance: [avance](../../plan-de-trabajo/avance/README.md).

| Campo | Valor |
|---|---|
| Historias | HU01 (6 funcionalidades) y HU09 funcionalidad 1 (CU-09.1, auditoría base) |
| Criterios de aceptación | 22 de HU01 (CA3.1 a CA3.3 retirados) + 4 de CU-09.1 = **26** |
| Requerimientos | RF01, RF02, RF03, RF04 (modificado), RF48, RF49, RF50 y RF44 |
| RNF citados | RNF10 (contraseñas), RNF11 (permiso en el servidor), RNF12 (auditoría inalterable), RNF17 (base independiente), RNF22 (sesión y bloqueo) |
| Criterios generales | CG1 a CG8 en todas las operaciones |
| Backend | `common/`, `cuentas`, `catalogos`, `auditoria` (base) |
| Frontend | `core/` (armazón, sesión, interceptores), `shared/`, `catalogos-usuarios` |
| Pantallas | W01 Inicio de sesión, W29 Usuarios, W30 Catálogos, W31 Parámetros |
| Ramas | Dos por módulo, una por parte: `feat/backend/modulo-01-cuentas` y `feat/frontend/modulo-01-cuentas` (y lo mismo para `modulo-02-catalogos` y `modulo-03-auditoria`) |

## 1. Decisiones (17/12/2026)

| N.º | Decisión | Dónde quedó |
|---|---|---|
| D1 | **Sistema independiente.** Usuarios y perfiles en tablas propias `pedidos.usuario` y `pedidos.rol`. No se lee, escribe ni simula ninguna tabla de otro sistema. Es lo que pide el RNF17 («base de datos independiente») | [ADR-18](../../arquitectura/adr/ADR-18-usuarios-propios-del-sistema-sin-correo.md), [ADR-04](../../arquitectura/adr/ADR-04-postgresql-16-con-esquema-propio-pedidos-independiente.md) |
| D2 | **Mismos campos que el sistema de ingresos de mineral** en `usuario` (modelo de usuario de Django), para que una integración futura no obligue a transformar datos | `02_tablas.sql`, [entidad-relacion.md](../../diagramas/entidad-relacion.md) |
| D3 | **El Administrador crea los usuarios** y les asigna uno de los tres perfiles del RF02: `UNIDAD_MINERA`, `OFICINA`, `ADMINISTRADOR` | CU-01.2 |
| D4 | **Sin correo.** No hay recuperación por enlace: el Administrador restablece la contraseña con una clave temporal que el usuario cambia al ingresar | RF04, CU-01.3, ADR-15 rechazada |
| D5 | **Bloqueo** al quinto intento con los campos `intentos_fallidos` y `bloqueado_hasta` del usuario; desbloqueo por el Administrador o tras 30 minutos. Sin django-axes | [ADR-09](../../arquitectura/adr/ADR-09-autenticacion-con-sesion-de-django-en-cookie-httponly-csrf-y.md) |
| D6 | **Desactivar** = `is_active = falso`; nunca se borra un usuario (RN19) | CU-01.2 |
| D7 | **Sesión de Django en cookie** httpOnly con CSRF | ADR-09 aceptada |
| D8 | **Rutas** de la sección 3.2 aceptadas | [API](../../arquitectura/api/README.md) |
| D9 | **Parámetros iniciales:** 30 min urgente, 180 min regular, 480 min de sesión, 5 intentos, 30 min de bloqueo | `06_datos_iniciales.sql`, D06 §13 |

Los perfiles siguen los nombres del RF02. Si se prefiere mostrar otras etiquetas en pantalla (por ejemplo, «Trabajador de mina» o «Empleado de oficina»), es un cambio de texto en el frontend que se registra en `interfaces-frontend.md`; los códigos de la base no cambian.

## 2. Tablas del módulo

| Tabla | App | Nota |
|---|---|---|
| `rol` | `cuentas` | Tres filas iniciales: `UNIDAD_MINERA`, `OFICINA`, `ADMINISTRADOR` |
| `usuario` | `cuentas` | Modelo de usuario de Django (`AUTH_USER_MODEL = "cuentas.Usuario"`): `username`, `password`, `last_login`, `is_superuser`, `nombres`, `apellidos`, `rol_id`, `cargo`, `is_active`, `is_staff`, `date_joined`, `intentos_fallidos`, `bloqueado_hasta`, `debe_cambiar_clave` |
| `unidad_medida`, `categoria_item`, `item_catalogo`, `motivo_no_envio`, `frente_area`, `tipo_equipo`, `tipo_vehiculo`, `taller_externo` | `catalogos` | Nombres únicos sin distinguir mayúsculas ni tildes (índices `ux_*` sobre `pedidos.normalizar`) |
| `parametro_sistema` | `catalogos` | Seis parámetros iniciales: los cinco de D9 y `foto_tamano_max_kb` |
| `evento_auditoria` | `auditoria` | Solo inserción: disparadores `tg_evento_auditoria_*` y permisos |

El primer Administrador se crea con un comando de gestión (`crear_administrador`), porque su contraseña se cifra con el algoritmo de Django.

## 3. Diseño

### 3.1 Backend

| Capa | `common/` | `cuentas` | `catalogos` | `auditoria` |
|---|---|---|---|---|
| models | — | `Usuario`, `Rol` | Los ocho catálogos y `ParametroSistema` | `EventoAuditoria` |
| repositories | — | `UsuarioRepositorio` y `RolRepositorio` (métodos estáticos, `bloquear(id)`) | Catálogo por nombre normalizado; ítems para sugerir | Inserción |
| reglas | `HoraLima`, errores de negocio | `reglas/usuarios.py`: nombre de usuario, clave temporal, regla del único Administrador | Validación de parámetros | — |
| services | `PublicadorEventos` | `autenticacion.py` (`iniciar_sesion`) y `usuarios.py` (`crear_usuario`, `editar_usuario`, `desactivar_usuario`, `activar_usuario`, `restablecer_clave`, `cambiar_clave`); cerrar sesión no tiene regla ni evento y lo hace la vista | `AgregarValorDeCatalogo`, `EditarValorDeCatalogo`, `DesactivarValorDeCatalogo`, `ActivarValorDeCatalogo`, `ConfigurarParametro` | `SuscriptorAuditoria`, `ReceptorSesion` |
| serializers | — | Usuario para listar y para escribir (sin `password`) | Un serializer por catálogo; parámetro | — |
| views | `manejador_errores` | `SesionViewSet`, `UsuarioViewSet` | `CatalogoViewSet`, `ParametroViewSet` | — |
| permissions | `PermisoPorPerfil` | Solo Administrador para `/usuarios/` | Solo Administrador para escribir | — |
| management/commands | — | `crear_administrador` | — | — |

### 3.2 Rutas (aceptadas el 17/12/2026)

| Ruta | Caso de uso |
|---|---|
| `GET /api/v1/sesion/csrf/` | Token CSRF |
| `POST /api/v1/sesion/iniciar/` | `iniciar_sesion` |
| `POST /api/v1/sesion/cerrar/` | Cierra la cookie de sesión (sin regla ni evento) |
| `GET /api/v1/sesion/actual/` | Usuario, perfil y si debe cambiar la clave (para los guards y el menú) |
| `POST /api/v1/sesion/cambiar-clave/` | `cambiar_clave` (obligatorio tras un restablecimiento) |
| `GET, POST /api/v1/usuarios/` · `PATCH /api/v1/usuarios/{id}/` | Listar, `crear_usuario`, `editar_usuario` |
| `POST /api/v1/usuarios/{id}/desactivar/` · `.../activar/` | `desactivar_usuario`, `activar_usuario` |
| `POST /api/v1/usuarios/{id}/restablecer-clave/` | `restablecer_clave` |
| `GET, POST /api/v1/catalogos/{catalogo}/` · `PATCH /api/v1/catalogos/{catalogo}/{id}/` | Listar, agregar, editar |
| `POST /api/v1/catalogos/{catalogo}/{id}/desactivar/` · `.../activar/` | Desactivar y activar un valor |
| `GET /api/v1/catalogos/parametros/` · `PATCH /api/v1/catalogos/parametros/{clave}/` | Listar y `ConfigurarParametro` |

`{catalogo}`: `unidades-medida`, `categorias-item`, `items`, `motivos-no-envio`, `frentes-area`, `tipos-equipo`, `tipos-vehiculo`, `talleres`.

### 3.3 Frontend

| Carpeta | Piezas |
|---|---|
| `core/auth/` | W01 `InicioSesionPage`; pantalla de cambio de clave obligatorio; `AuthService` (sesión actual); `sesionGuard`, `perfilGuard` |
| `core/interceptors/` | Credenciales (cookie y `X-CSRFToken`), errores (401, 403, 409) y conexión (D06 §8.2) |
| `core/data/` | `CrudServiceBase<T>` |
| `core/layout/` | Armazón con menú lateral y barra inferior por perfil (D05 §5.1) |
| `shared/` | Pipe `fechaLima`, `app-tabla-paginada`, `app-estado-vacio`, `app-dialogo-motivo`, `app-etiqueta-estado` |
| `features/catalogos-usuarios/` | `data-access/` (usuarios, catálogos, parámetros); `pages/` W29 `UsuariosPage`, W30 `CatalogosPage`, W31 `ParametrosPage`; `ui/` formulario de usuario, de valor de catálogo y diálogo de clave temporal |
| Tema | Material con las variables de `src/styles/_variables.scss` |

Detalles del D05: W01 informa los intentos restantes desde el tercer fallo y bloquea al quinto, sin decir qué dato falló; W29 muestra estado y último acceso, con «Editar», «Restablecer contraseña» y «Desactivar»; W30 tiene los ocho catálogos en pestañas laterales; W31 avisa que los plazos son configurables.

## 4. Criterios de aceptación y sus pruebas

Nivel: **S** caso de uso sin HTTP · **A** API · **F** frontend · **B** base de datos.

### CU-01.1 Iniciar sesión según el perfil

| CA | Resumen | Prueba |
|---|---|---|
| CA1.1 | Usuario activo entra y ve solo las opciones de su perfil | S · F (menú por perfil) |
| CA1.2 | Credenciales inválidas: mensaje que no revela el dato | S · A (mismo mensaje para usuario y clave) |
| CA1.3 | Quinto intento fallido bloquea y queda en la auditoría | S (bloqueo y evento `SESION_FALLIDA`) |
| CA1.4 | Usuario desactivado no entra | S |
| CA1.5 | Sesión vencida por inactividad pide entrar otra vez | A (401) · F (interceptor) |
| CA1.6 | Función sin permiso rechazada por la URL y por la API | A (403) · F (guard) |

### CU-01.2 Gestionar usuarios y perfiles

| CA | Resumen | Prueba |
|---|---|---|
| CA2.1 | Registrar con nombres, apellidos, usuario y perfil: queda activo y entra | S · A |
| CA2.2 | Nombre de usuario repetido: se impide | S · B (`uq_usuario_username`) |
| CA2.3 | Desactivar: no entra y su historial se conserva | S |
| CA2.4 | Eliminar: solo se permite desactivar | A (sin `DELETE`: 405) |
| CA2.5 | Único Administrador activo: no se desactiva ni cambia de perfil | S |

### CU-01.3 Recuperar la contraseña (por el Administrador)

| CA | Resumen | Prueba |
|---|---|---|
| CA3.4 | El Administrador restablece: clave temporal, cambio obligatorio al ingresar, nunca se ve la anterior; también desbloquea | S · A · F (diálogo de clave temporal y cambio obligatorio) |

CA3.1 a CA3.3 retirados (ADR-18): no se programan ni se prueban.

### CU-01.4 Gestionar los catálogos base

| CA | Resumen | Prueba |
|---|---|---|
| CA4.1 | Recién instalado, los catálogos tienen los valores del D03 §9.8 | S (migración de datos) |
| CA4.2 | Agregar o desactivar se refleja sin alterar registros anteriores | S |
| CA4.3 | Valor existente con otras mayúsculas o tildes: se impide | S · B (índice `ux_*`) |
| CA4.4 | Valor en uso: solo se desactiva | A (sin `DELETE`) |

### CU-01.5 Alimentar el catálogo de ítems con el uso

| CA | Resumen | Prueba |
|---|---|---|
| CA5.1 | Descripción nueva de un pedido entra al catálogo | **En M02** (dentro de `RegistrarPedido`); en M01, el método del repositorio con su prueba |
| CA5.2 | Misma descripción con otra escritura no se duplica | S (repositorio) · completa en M02 |
| CA5.3 | Desactivar una descripción la quita de las sugerencias sin alterar pedidos | S |

### CU-01.6 Configurar los parámetros de operación

| CA | Resumen | Prueba |
|---|---|---|
| CA6.1 | Las alertas posteriores usan el nuevo plazo | S (el parámetro se lee en cada uso) · completa en M07 |
| CA6.2 | Vacío, cero o negativo: rechazado con mensaje claro | S · F |
| CA6.3 | Cambio queda en la auditoría con valor anterior y nuevo | S |

### CU-09.1 Auditar cada operación

| CA | Resumen | Prueba |
|---|---|---|
| CA1.1 | Toda creación, modificación, cambio de estado o anulación inserta su registro | S (en cada caso de uso de M01) |
| CA1.2 | Nadie, ni el Administrador, modifica ni borra la auditoría | B (disparadores y permisos) · A (no hay ruta) |
| CA1.3 | Una operación revertida no deja auditoría | S (transacción) |
| CA1.4 | Inicios de sesión exitosos y fallidos quedan auditados | S |

## 5. Riesgos

| Riesgo | Mitigación |
|---|---|
| El modelo de usuario de Django se fija antes de la primera migración de una app; la base local ya tiene `auth_user` de Django | En F1 se reinicia la base local (`docker compose down -v`), que no tiene datos |
| La clave temporal se muestra una vez en pantalla | Solo al Administrador, en un diálogo que no la guarda; nunca va a la auditoría ni a los registros |
| CA1.6 y CG1 dependen de que cada ruta declare su permiso | `PermisoPorPerfil` por defecto en todas las vistas, y prueba de 403 por ruta |

## 6. Avance

El avance de cada módulo se registra en [docs/plan-de-trabajo/avance/](../../plan-de-trabajo/avance/README.md): [módulo 1 · cuentas](../../plan-de-trabajo/avance/modulo-01-cuentas.md).
