# Plan de desarrollo por módulo

Cómo se construye el sistema desde el 17/12/2026: **módulo por módulo, backend y frontend a la par**. Cada módulo se entrega completo (datos, reglas, API, pantallas y pruebas) en su propia rama y su propio PR, en fases con una puerta de verificación cada una. El procedimiento paso a paso está en la skill `desarrollar-modulo`.

> **Decisión del usuario (17/12/2026).** En la tesis LogisticaMinera se hizo primero todo el backend y al final todo el frontend. Aquí cada módulo se cierra con sus dos partes. No cambia el alcance ni los criterios del D04: cambia el orden de construcción. Las fechas de referencia siguen siendo las de [sprints.md](sprints.md); si un módulo no cabe, se difieren primero sus funcionalidades deseables e importantes, como dice el D04 §9.

## 1. Orden de los módulos

El orden sigue las dependencias entre apps (D08 §4.1) y el sprint en que el D04 pone cada requerimiento.

| # | Módulo | Casos de uso | Backend (apps) | Frontend (features) | Pantallas | Sprints del D04 | Necesita |
|---|---|---|---|---|---|---|---|
| 1 | [M01 Acceso, usuarios y catálogos](../modulos/M01-acceso-usuarios-catalogos/README.md) | CU-01.1 a CU-01.6, más CU-09.1 (auditoría base) | `core`, `cuentas`, `catalogos`, `auditoria` (base) | `core/` (armazón, sesión, interceptores), `catalogos-usuarios` | W01, W29, W30, W31 | S1, S4, S5 | — |
| 2 | [M02 Registro de pedidos](../modulos/M02-registro-pedidos/README.md) | CU-02.1 a CU-02.8 | `pedidos` | `pedidos`, `offline/` | W02, W05–W08, W32, W33 | S1–S4 | M01 |
| 3 | [M03 Atención en la oficina](../modulos/M03-atencion-oficina/README.md) | CU-03.1, CU-03.2, CU-04.1 a CU-04.8 | `atencion` | `atencion` | W03, W09–W14 | S1–S5 | M02 |
| 4 | [M07 Notificaciones y alertas](../modulos/M07-notificaciones-alertas/README.md) | CU-08.1 a CU-08.3 | `notificaciones` | `notificaciones-push/`, `reportes-bandeja` (W25) | W25, W31 (plazos) | S2, S4, S5 | M02, M03 |
| 5 | [M04 Despacho y traslado](../modulos/M04-despacho-traslado/README.md) | CU-05.1 a CU-05.5 | `despachos` | `despachos` | W15–W18, W21 | S3, S5 | M03 |
| 6 | [M05 Recepción y faltantes](../modulos/M05-recepcion-faltantes/README.md) | CU-06.1 a CU-06.3 | `despachos` | `despachos` (`/recepcion`) | W19, W20 | S3, S5 | M04 |
| 7 | [M06 Mantenimiento de equipos](../modulos/M06-mantenimiento-equipos/README.md) | CU-07.1 a CU-07.8 | `mantenimiento` (y `despachos` para CU-07.4) | `mantenimiento` | W22–W24 | S4, S5 | M01, M04 |
| 8 | [M08 Auditoría e historial](../modulos/M08-auditoria-historial/README.md) | CU-09.2 a CU-09.4 (CU-09.1 ya en M01) | `auditoria` | `reportes-bandeja` | W26, W28 | S1, S3, S5 | M02, M03, M06 |
| 9 | [M09 Reportes](../modulos/M09-reportes/README.md) | CU-10.1 a CU-10.3 | `reportes` | `reportes-bandeja` | W04, W27 | S5 | Todos |

### Dependencias cruzadas que el orden resuelve

| Caso | Cómo se resuelve |
|---|---|
| Toda escritura se audita desde la primera (CG3, RF44 en el Sprint 1) | M01 entrega CU-09.1: `SuscriptorAuditoria`, `ReceptorSesion` y la tabla `evento_auditoria`. M08 agrega después las consultas |
| CU-01.5 «Alimentar el catálogo de ítems con el uso» ocurre al registrar un pedido | M01 deja el catálogo y su desactivación (CA5.3); la incorporación automática (CA5.1, CA5.2) se termina y se prueba en M02, dentro de `RegistrarPedido` |
| Los avisos de pedidos, decisiones y respuestas (M02, M03) | Los casos de uso publican sus eventos desde el principio (Observer, D08 §3.2). M07 agrega los suscriptores y el push sin tocar esos casos de uso (abierto/cerrado) |
| CU-07.4 «Incluir equipos en los despachos» | M04 construye el despacho de ítems. M06 agrega los equipos a `RegistrarDespacho` y `ConfirmarRecepcion` con sus pruebas |
| W31 Parámetros sirve a M01 (RF50) y a M07 (plazos de alerta) | M01 construye la pantalla y la tabla; M07 lee los plazos |

## 2. Las fases de cada módulo

Todas las fases tienen una **puerta**: no se pasa a la siguiente sin cumplirla. Cada fase termina con sus commits; el módulo termina con el push y el PR (skill `flujo-git-y-sprints`).

| Fase | Qué se hace | Skills | Puerta |
|---|---|---|---|
| **F0 · Preparación** | Ficha de contexto de cada caso de uso del módulo; pendientes que lo afectan resueltos o con propuesta aceptada; issue por caso de uso; rama `mNN-nombre` | `contexto-proyecto`, `leer-contexto-modulo`, `flujo-git-y-sprints` | El usuario aprueba la ficha del módulo |
| **F1 · Datos** | Modelos y migraciones de las tablas del módulo, permisos de base y datos iniciales | `modelos-desde-er` | Esquema igual al D07 (diferencia vacía o documentada); `make migrate` en verde |
| **F2 · Reglas y casos de uso** | Pruebas de cada criterio primero, en rojo; luego máquinas de estado, casos de uso y eventos | `pruebas-desde-criterios`, `maquina-estados`, `caso-de-uso-backend`, `eventos-auditoria-notificaciones` | Todas las pruebas de criterios (nivel servicio) en verde |
| **F3 · API** | Vistas, serializers, rutas, permisos, OpenAPI y solicitudes de Postman | `endpoint-api` | Pruebas de API (éxito, 400, 403, 409) en verde; `/api/docs/` describe las rutas nuevas |
| **F4 · Frontend** | Servicios de `data-access/`, páginas, piezas de `ui/` y sus pruebas, sobre la API real | `feature-angular`, `pedidos-sin-conexion` (M02) | Pruebas, lint y build del frontend en verde; recorrido de cada pantalla a 360, 768 y 1280 px contra la API de Docker |
| **F5 · Validación** | Revisión del código completo del módulo contra la documentación y las reglas de escritura | `codigo-legible`, `solid-buenas-practicas-backend`, `solid-buenas-practicas-frontend`, `validar-contra-docs` | Informe sin «No cumple»; `make check` en verde |
| **F6 · Cierre** | Documentación afectada, trazabilidad, definición de terminado y entrega | `actualizar-docs`, `revisar-trazabilidad`, `flujo-git-y-sprints` | DoD y CG1–CG8 cumplidos; `validar_docs.py` en 0; comandos de push y PR entregados al usuario |

`codigo-legible` y las skills de SOLID se aplican **en todas las fases donde se escribe código**; en F5 se comprueban de punta a punta.

## 3. Módulo 1 · M01 Acceso, usuarios y catálogos

Primer módulo. Además de sus casos de uso, construye lo transversal que todos los demás necesitan, **solo lo que M01 usa**.

### Alcance

| Caso de uso | RF | Sprint del D04 | Actor | Nota |
|---|---|---|---|---|
| [CU-01.1](../modulos/M01-acceso-usuarios-catalogos/casos-de-uso/CU-01.1-iniciar-sesion-segun-el-perfil.md) Iniciar sesión según el perfil | RF01, RF02 | S1 | Usuario del sistema | Bloqueo al quinto intento, sesión por inactividad |
| [CU-01.2](../modulos/M01-acceso-usuarios-catalogos/casos-de-uso/CU-01.2-gestionar-usuarios-y-perfiles.md) Gestionar usuarios y perfiles | RF03 | S1 | Administrador | Sobre `public.usuario` de la tesis |
| [CU-01.3](../modulos/M01-acceso-usuarios-catalogos/casos-de-uso/CU-01.3-recuperar-la-contrasena.md) Recuperar la contraseña | RF04 | S1 | Usuario del sistema | Correo con el backend de consola en desarrollo |
| [CU-01.4](../modulos/M01-acceso-usuarios-catalogos/casos-de-uso/CU-01.4-gestionar-los-catalogos-base.md) Gestionar los catálogos base | RF48 | S1 | Administrador | Valores iniciales del D03 §9.8 |
| [CU-01.5](../modulos/M01-acceso-usuarios-catalogos/casos-de-uso/CU-01.5-alimentar-el-catalogo-de-items-con-el-uso.md) Alimentar el catálogo de ítems con el uso | RF49 | S4 | Administrador | CA5.3 aquí; CA5.1 y CA5.2 en M02 |
| [CU-01.6](../modulos/M01-acceso-usuarios-catalogos/casos-de-uso/CU-01.6-configurar-los-parametros-de-operacion.md) Configurar los parámetros de operación | RF50 | S5 | Administrador | Plazos propuestos: 30 y 180 min, sesión de 480 min |
| [CU-09.1](../modulos/M08-auditoria-historial/casos-de-uso/CU-09.1-auditar-cada-operacion.md) Auditar cada operación | RF44 | S1 | Administrador | Base para todos los módulos (CG3) |

### Lo transversal que construye

| Backend (`core/`) | Frontend (`core/` y `shared/`) |
|---|---|
| `CasoDeUso` (Template Method) | Armazón con menú por perfil (D05 §5.1) |
| `ErrorNegocio` y sus 4 subclases, `ManejadorErrores` | W01 Inicio de sesión, `AuthService`, `sesionGuard`, `perfilGuard` |
| `PermisoPorPerfil` | Interceptores de credenciales (CSRF), errores y conexión |
| `EventoDominio`, `PublicadorEventos` (Observer) | `CrudServiceBase<T>` e interfaces del OpenAPI |
| `RepositorioBase[T]` con bloqueo y `version` | Pipe `fechaLima`, `app-tabla-paginada`, `app-estado-vacio`, `app-dialogo-motivo` |
| `HoraLima` (reloj inyectable) | Tema de Material con las variables del D05 |

`GeneradorCodigo` y las máquinas de estado no entran: M01 no los usa (M02 y M03).

### Tablas

`public.usuario` y `public.rol` (tesis, `managed=False`), `usuario_perfil`, `unidad_medida`, `categoria_item`, `item_catalogo`, `motivo_no_envio`, `frente_area`, `tipo_equipo`, `tipo_vehiculo`, `taller_externo`, `parametro_sistema` (D07 §14, [diseno-por-historia.md](../trazabilidad/diseno-por-historia.md)) y `evento_auditoria` (CU-09.1).

### Pendientes que se resuelven en su F0

| Punto | Fuente | Qué se necesita |
|---|---|---|
| Estructura real de `usuario` y `rol` de la tesis | D07 §15 punto 1 | La copia de la base de la tesis, o confirmar las columnas simuladas del script 01 |
| Crear y editar usuarios en la tabla de la tesis | D07 §15 punto 2 | Confirmar la propuesta (INSERT y UPDATE sin cambiar la estructura) |
| Autenticación con sesión de Django, CSRF y bloqueo | ADR-09, propuesta | Confirmar el ADR |
| Correo de recuperación | ADR-15, propuesta | En desarrollo, correo por consola; el proveedor se decide antes de producción |
| Rutas de catálogos y parámetros | `docs/arquitectura/api/README.md`, nota final | Definirlas con sus pantallas (W30, W31) y registrarlas en la tabla de la API |
| Plazos de alerta y sesión | D07 §15 punto 5 | Confirmar 30, 180 y 480 minutos como valores iniciales |

### Fases de M01

| Fase | Backend | Frontend |
|---|---|---|
| F0 | Fichas de CU-01.1 a CU-01.6 y CU-09.1; pendientes de arriba | Fichas de W01, W29, W30, W31 |
| F1 | Modelos de `cuentas`, `catalogos` y `auditoria`; datos iniciales (06_datos_iniciales.sql); permisos con el `REVOKE` de auditoría | — |
| F2 | `core/` transversal; casos de uso de sesión, usuarios, catálogos, parámetros y auditoría | — |
| F3 | `/sesion/`, `/usuarios/`, `/catalogos/`, parámetros; OpenAPI; Postman «00 · Sesión» y «M01» | — |
| F4 | — | Armazón, W01, W29, W30, W31; interceptores, guards, `CrudServiceBase`, componentes compartidos |
| F5 | Validación completa del módulo | Validación completa del módulo |
| F6 | Docs, trazabilidad, rama `m01-acceso-usuarios-catalogos`, PR | Ídem |

## 4. Avance

| Módulo | Rama | Estado | PR |
|---|---|---|---|
| HT01 Entorno y estándares | `ht01-entorno-y-estandares` | Terminado (17/12/2026) | Por abrir |
| M01 | `m01-acceso-usuarios-catalogos` | Siguiente | — |
| M02 a M09 | `mNN-nombre` | Pendiente | — |

Se actualiza al cerrar cada módulo (fase F6).
