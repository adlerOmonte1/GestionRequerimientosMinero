# Plan de desarrollo por módulo

Cómo se construye el sistema. **Un módulo es una carpeta de app del backend** (`cuentas`, `catalogos`, `auditoria`…), como en la tesis LogisticaMinera. Cada módulo se termina en dos partes, en este orden:

| Parte | Qué se entrega | Se comprueba con |
|---|---|---|
| **N-B · Backend** | La carpeta de la app completa: modelos, migraciones, repositorios, dominio, servicios, serializers, vistas, rutas y pruebas | Su colección de **Postman** recorrida con éxito contra la API de Docker, y `make check` |
| **N-F · Frontend** | Las pantallas de Angular que usan esa app, sobre la API real | Recorrido de cada pantalla a 360, 768 y 1280 px, y `make check` |

El autor lo pide así: «haz el módulo 1-B», y cuando está probado en Postman, «haz el módulo 1-F». El procedimiento paso a paso está en la skill `desarrollar-modulo`.

> **Decisión del usuario (17/12/2026).** Se avanza por carpeta completa para que el código sea 100 % funcional y para que el autor entienda el flujo dentro de cada carpeta. No se escribe código de otra app por adelantado. Esto reemplaza el plan anterior de «M01 a M09 en fases F0 a F6».

> **Módulo de construcción y módulo de documentación no son lo mismo.** Los casos de uso siguen en `docs/modulos/M01-*` a `M09-*`, ordenados por épica del D04, y ahí no cambia nada. Un módulo de construcción toma los casos de uso de una o varias de esas carpetas: la columna «Documentación» de la tabla dice de cuáles. Ejemplo: **Módulo 1 · cuentas** toma CU-01.1 a CU-01.3 de `M01`.

## 1. Los nueve módulos

El orden sigue las dependencias entre apps del D08 §4.1, que comprueba `backend/common/tests/test_dependencias_entre_apps.py`: una app solo usa las que ya están construidas.

| N.º | Módulo (carpeta) | Casos de uso | Tablas | Rutas `/api/v1/` | Pantallas (N-F) | Documentación | Necesita |
|---|---|---|---|---|---|---|---|
| 1 | `cuentas` | CU-01.1, CU-01.2, CU-01.3 | `rol`, `usuario` | `/sesion/…`, `/usuarios/…` | Armazón y menú por perfil, W01 Inicio de sesión, cambio de clave obligatorio, W29 Usuarios | M01 | — |
| 2 | `catalogos` | CU-01.4, CU-01.5 (CA5.3), CU-01.6, CU-05.1 (vehículos y choferes, decisión B8), CU-07.5 (talleres) | Los ocho catálogos, `parametro_sistema`, `chofer`, `vehiculo` | `/catalogos/{catalogo}/…`, `/catalogos/parametros/…`, `GET y POST /vehiculos/` | W30 Catálogos, W31 Parámetros | M01, M04, M06 | 1 |
| 3 | `auditoria` | CU-09.1, CU-09.4 | `evento_auditoria` | `/auditoria/…` | W28 Auditoría | M08 | 1 |
| 4 | `pedidos` | CU-02.1 a CU-02.8, CU-01.5 (CA5.1, CA5.2), CU-09.2 (pedidos e ítems) | `pedido`, `pedido_item`, `consulta_item`, `pedido_lectura`, `historial_estado_pedido`, `historial_estado_item`; `contador_correlativo` en `common` | `/pedidos/…`, `/items/…` (editar, anular, responder, foto), `…/historial/` | W02, W05 a W08, W32, W33; borradores sin conexión (`offline/`) | M02, M08 | 1, 2 |
| 5 | `atencion` | CU-03.1, CU-03.2, CU-04.1 a CU-04.8 | `asignacion_item` | `/pedidos/bandeja/`, `/pedidos/{codigo}/leido/`, `/items/{id}/decidir/`, `…/asignar/`, `…/marcar-comprado/`, `…/revertir/`, `…/reevaluar/` | W03, W09 a W14 | M03 | 4 |
| 6 | `notificaciones` | CU-08.1 a CU-08.3 | `notificacion`, `suscripcion_push` | `/notificaciones/…`, `/suscripciones-push/` | W25 Notificaciones; push (`notificaciones-push/`) | M07 | Escucha los eventos de 4 y 5 |
| 7 | `mantenimiento` | CU-07.1 a CU-07.3, CU-07.5 (CA5.2), CU-07.6 a CU-07.8, CU-09.2 (órdenes) | `equipo`, `orden_mantenimiento`, `historial_estado_orden` | `/ordenes/…`, `/equipos/…` | W22 a W24 | M06, M08 | 2 |
| 8 | `despachos` | CU-05.2 a CU-05.5, CU-05.1 (CA1.4, registro desde el despacho), CU-06.1 a CU-06.3, CU-07.4 | `despacho`, `despacho_detalle` | `/despachos/…`, `/vehiculos/{id}/historial/` | W15 a W21 | M04, M05, M06 | 2, 5, 7 |
| 9 | `reportes` | CU-10.1 a CU-10.3, CU-09.3 (búsqueda) | — (solo lee) | `/reportes/…` | W04 Inicio del Administrador, W26 Búsqueda, W27 Reportes | M09, M08 | 4, 7, 8 |

Notas del reparto:

- Las tablas de cada módulo se confirman en su paso B0 con `docs/trazabilidad/diseno-por-historia.md` y el D07. Si una tabla resulta de otra app, se corrige esta tabla antes de seguir.
- `pedido_lectura` pasó del módulo 5 al 4 (21/12/2026): los pedidos registrados por la oficina nacen leídos (CA4.2) y solo se edita un ítem si nadie lo leyó (CA5.2). `contador_correlativo` vive en `common` porque lo usan pedidos, despachos y mantenimiento.
- Un criterio que necesita otra app se prueba en el módulo que la trae. Ejemplos: CU-07.5 CA5.2 (taller obligatorio en `EN_TALLER`) se prueba en el módulo 7, y CU-05.1 CA1.4 (registrar el vehículo desde el despacho) en el módulo 8.
- W21 Vehículos usa la API del módulo 2, pero vive en el feature `despachos` (interfaces-frontend.md), así que se hace en 8-F.
- El código común (`common/` en el backend, `core/` y `shared/` en el frontend) se crea **cuando un módulo lo necesita por primera vez**, en ese mismo módulo.

### Lo que cruza módulos

| Caso | Cómo se resuelve |
|---|---|
| Toda escritura se audita (RF44, CG3), pero `auditoria` es el módulo 3 | Desde el módulo 1, cada caso de uso **publica un evento** (Observer, D08 §3.2): «usuario creado», «sesión fallida»… En el módulo 3, `SuscriptorAuditoria` y `ReceptorSesion` los escuchan y los guardan en la misma transacción, sin tocar `cuentas` ni `catalogos`. Desde el módulo 4, todo queda auditado al instante |
| Avisos de pedidos, decisiones y respuestas (módulos 4 y 5) | Los casos de uso publican sus eventos; en el módulo 6, `notificaciones` los escucha y envía el push sin tocarlos |
| CU-01.5: el catálogo de ítems crece al registrar un pedido | El módulo 2 deja el catálogo y su desactivación (CA5.3); la incorporación automática (CA5.1, CA5.2) se hace en el módulo 4, dentro de `RegistrarPedido` |
| CU-07.4: equipos en los despachos | El módulo 7 deja los equipos y las órdenes; el módulo 8 los incluye en `RegistrarDespacho` y `ConfirmarRecepcion` |
| W31 Parámetros sirve al módulo 2 (RF50) y al 6 (plazos de alerta) | El módulo 2 construye la pantalla y la tabla; el módulo 6 lee los plazos |

## 2. Cómo se construye cada módulo

Cada paso termina en su **puerta**: no se pasa al siguiente sin cumplirla. Cada paso termina con sus commits, entregados como comandos para copiar (skill `flujo-git-y-sprints`).

### N-B · Backend, hasta Postman

| Paso | Qué se hace | Skills | Puerta |
|---|---|---|---|
| **B0 · Preparación** | Ficha del módulo: casos de uso, criterios y la prueba de cada uno, tablas, rutas, pantallas y pendientes. Rama del módulo | `contexto-proyecto`, `leer-contexto-modulo`, `flujo-git-y-sprints` | El autor aprueba la ficha |
| **B1 · Datos** | Modelos, migraciones, datos iniciales y permisos de base | `modelos-desde-er` | Esquema igual al D07 (`scripts/db/comparar_con_d07.sh <tablas>`); `make migrate` en verde |
| **B2 · Reglas** | Primero las pruebas de cada criterio, en rojo. Luego repositorios, dominio (estados, políticas), servicios (casos de uso) y eventos | `pruebas-desde-criterios`, `maquina-estados`, `caso-de-uso-backend`, `eventos-auditoria-notificaciones` | Pruebas de criterios (nivel servicio) en verde |
| **B3 · API** | Serializers, vistas, rutas, permisos por perfil, OpenAPI y la colección de Postman de la app | `endpoint-api` | Pruebas de API (éxito, 400, 403, 409) en verde; `/api/docs/` describe las rutas |
| **B4 · Validación** | Revisión de toda la carpeta contra la documentación y las reglas de escritura; recorrido de la colección de Postman; documentación del módulo y descripción del PR | `codigo-legible`, `solid-buenas-practicas-backend`, `validar-contra-docs`, `actualizar-docs`, `flujo-git-y-sprints` | Informe sin «No cumple»; `make check` en verde; **Postman en verde contra Docker**; comandos de push y PR del backend entregados |

### N-F · Frontend

| Paso | Qué se hace | Skills | Puerta |
|---|---|---|---|
| **F1 · Acceso a la API** | Interfaces desde el OpenAPI y servicios de `data-access/` | `feature-angular` | Pruebas de los servicios en verde |
| **F2 · Pantallas** | `pages/` y piezas de `ui/`, con el tema y los componentes compartidos | `feature-angular` (+ `pedidos-sin-conexion` en el módulo 4) | Pruebas de componentes en verde |
| **F3 · Recorrido** | Cada pantalla contra la API real de Docker, con cada perfil | `feature-angular` | Recorrido a 360, 768 y 1280 px sin errores |
| **F4 · Validación y cierre** | Revisión del frontend; documentación y trazabilidad del módulo; push y PR del frontend | `codigo-legible`, `solid-buenas-practicas-frontend`, `validar-contra-docs`, `actualizar-docs`, `revisar-trazabilidad`, `flujo-git-y-sprints` | `make check` y `validar_docs.py` en verde; DoD y CG1–CG8; comandos de push y PR entregados |

`codigo-legible` y las skills de SOLID se aplican en **todos** los pasos donde se escribe código; en B4 y F4 se comprueban de punta a punta. Al terminar cada paso se explica al autor qué hace cada archivo nuevo.

### Ramas y PR

Dos ramas por módulo, una por parte, con su propio PR: `feat/backend/modulo-NN-carpeta` (PR al cerrar B4) y `feat/frontend/modulo-NN-carpeta` (PR al cerrar F4). El formato exacto está en [convenciones](../arquitectura/estructura/convenciones.md#nombre-de-las-ramas), que es la única definición; la rama del frontend se crea cuando el PR del backend ya se integró.

## 3. Módulo 1 · `cuentas`

Primer módulo. Además de sus casos de uso, crea lo común que necesita, **solo eso**. Ficha aprobada: [ficha de implementación](../modulos/M01-acceso-usuarios-catalogos/ficha-de-implementacion.md) (sus secciones de `cuentas`).

| Campo | Valor |
|---|---|
| Casos de uso | [CU-01.1](../modulos/M01-acceso-usuarios-catalogos/casos-de-uso/CU-01.1-iniciar-sesion-segun-el-perfil.md) Iniciar sesión según el perfil · [CU-01.2](../modulos/M01-acceso-usuarios-catalogos/casos-de-uso/CU-01.2-gestionar-usuarios-y-perfiles.md) Gestionar usuarios y perfiles · [CU-01.3](../modulos/M01-acceso-usuarios-catalogos/casos-de-uso/CU-01.3-recuperar-la-contrasena.md) Recuperar la contraseña (por el Administrador) |
| Requerimientos | RF01, RF02, RF03, RF04 (modificado); RNF10, RNF11, RNF22 |
| Decisiones | Usuarios propios sin correo (ADR-18); sesión en cookie con CSRF y bloqueo al quinto intento (ADR-09); desactivar en vez de borrar (RN19) |
| Tablas (B1) | `rol`, `usuario` (`AUTH_USER_MODEL = "cuentas.Usuario"`) |
| `common/` que estrena (B2 y B3) | Errores de negocio y `manejador_errores`, `PermisoPorPerfil`, `HoraLima`, `EventoDominio` y `PublicadorEventos` (ADR-19) |
| Rutas (B3) | `GET /sesion/csrf/`, `POST /sesion/iniciar/`, `POST /sesion/cerrar/`, `GET /sesion/actual/`, `POST /sesion/cambiar-clave/`; `GET, POST /usuarios/`, `PATCH /usuarios/{id}/`, `POST /usuarios/{id}/desactivar/`, `…/activar/`, `…/restablecer-clave/` |
| Postman (B3, B4) | «01 · Sesión» y «01 · Usuarios», con las variables de entorno de la colección |
| Eventos que publica | Sesión iniciada, sesión fallida, usuario creado, editado, desactivado o activado, clave restablecida (los guarda el módulo 3) |
| Frontend (1-F) | Con la estructura del frontend de la tesis (ADR-21): `core/` (armazón con menú por perfil, `AutenticacionService`, guards de sesión y permiso, interceptores de credenciales, errores y tiempo de espera), `models/`, `shared/` y el sistema de estilos; `features/auth`: W01, cambio de clave obligatorio y W29 Usuarios |

## 4. Fechas de referencia

Las fechas siguen siendo las de [sprints.md](sprints.md) (D04 §9). El orden por carpeta no coincide exactamente con el orden de los sprints, que se arma por historia; no cambia el alcance ni los criterios. Si un módulo no cabe en su sprint, se difieren primero sus funcionalidades deseables e importantes (D04 §9).

## 5. Avance

| Módulo | N-B | N-F | PR backend | PR frontend |
|---|---|---|---|---|
| HT01 Entorno y estándares (rama `ht01-entorno-y-estandares`) | Terminado (17/12/2026) | — | Por abrir | — |
| 1 · `cuentas` | B0 a B4 terminados y verificados en Docker (21/12/2026) | F1 a F4 terminados y recorridos en Docker (21/12/2026) | En `main` | En `main` |
| 2 · `catalogos` | B0 a B4 terminados y verificados en Docker (21/12/2026) | Terminado y recorrido en Docker (21/12/2026) | PR #36 | PR #34 |
| 3 · `auditoria` | B0 a B4 terminados y verificados en Docker (21/12/2026) | F1 a F4 terminados y recorridos en Docker (21/12/2026) | PR #37 | [descripción](avance/pr/frontend-modulo-03-auditoria.md) |
| 4 · `pedidos` | B0 a B4 terminados y verificados en Docker (21/12/2026) | F1 a F4 terminados y recorridos en Docker (21/12/2026) | [descripción](avance/pr/backend-modulo-04-pedidos.md) | [descripción](avance/pr/frontend-modulo-04-pedidos.md) |
| 5 a 9 | — | — | — | — |

Se actualiza al cerrar cada paso.
