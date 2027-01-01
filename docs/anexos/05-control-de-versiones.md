# Anexo 05 · Control de versiones

Insumo para el documento D11. Datos tomados de Git y de GitHub el 30/12/2026.

## 1. Repositorio

| Dato | Valor |
|---|---|
| Repositorio | `github.com/adlerOmonte1/GestionRequerimientosMinero` (público) |
| Rama principal | `main`, en el commit `414d470` |
| Commits sin contar fusiones | 82 |
| PR | 18 integrados, 1 cerrado sin integrar, ninguno abierto |
| Etiquetas de versión | **Ninguna creada** |
| Integración continua | No configurada (`.github/workflows/` sin flujos) |
| Incidencias de GitHub | Historias #3 a #31 cerradas; #32 (HT03, despliegue) abierta |

## 2. Convenciones (`docs/arquitectura/estructura/convenciones.md`)

- **Ramas:** dos por módulo, `feat/backend/modulo-NN-carpeta` y `feat/frontend/modulo-NN-carpeta`.
- **Commits:** formato convencional `tipo(ámbito): descripción (HUxx CAx.y)`.
- **Integración:** por solicitud de cambios (PR) hacia `main`, con la plantilla `.github/pull_request_template.md`.
- **Prohibido:** `push --force` a `main` y subir archivos `.env`.

## 3. Versiones **(propuesta: no existen todavía)**

| Versión | Sprint | Fin del sprint (D04) | Contenido previsto |
|---|---|---|---|
| v0.1.0 | S1 | 23/12/2026 | Acceso, registro de pedidos, auditoría base |
| v0.2.0 | S2 | 30/12/2026 | Atención en la oficina, avisos, pedidos sin conexión |
| v0.3.0 | S3 | 06/01/2027 | Despacho y recepción |
| v0.4.0 | S4 | 13/01/2027 | Mantenimiento y notificaciones |
| v1.0.0 | S5 | 22/01/2027 | Reportes, despliegue y estabilización |

Como la construcción va adelantada, el código de `main` ya contiene los nueve módulos. Las versiones se pueden etiquetar cuando se decida; este anexo no afirma que alguna se haya publicado.

## 4. Solicitudes de cambio

| PR | Rama → destino | Estado | Fecha de integración | Commits |
|---|---|---|---|---|
| #1 | `ht01-entorno-y-estandares` → `main` | Integrado | 17/12 | 4 |
| #2 | `modulo-01-cuentas` → `main` | Integrado | 17/12 | 9 |
| #33 | `feat/backend/modulo-01-cuentas` → `main` | Cerrado sin integrar | — | 0 |
| #34 | `feat/frontend/modulo-02-catalogos` → `main` | Integrado | 21/12 | 16 |
| #35 | `main` → `feat/backend/modulo-01-cuentas` | Integrado | 21/12 | 0 |
| #36 | `feat/backend/modulo-02-catalogos` → `main` | Integrado | 21/12 | 6 |
| #37 | `feat/backend/modulo-03-auditoria` → `main` | Integrado | 21/12 | 5 |
| #38 | `feat/frontend/modulo-03-auditoria` → `main` | Integrado | 21/12 | 6 |
| #39 | `feat/backend/modulo-04-pedidos` → `main` | Integrado | 22/12 | 5 |
| #40 | `feat/frontend/modulo-04-pedidos` → `main` | Integrado | 22/12 | 4 |
| #41 | `feat/backend/modulo-05-atencion` → `main` | Integrado | 22/12 | 6 |
| #42 | `feat/frontend/modulo-05-atencion` → `main` | Integrado | 22/12 | 3 |
| #43 | `feat/backend/modulo-07-mantenimiento` → `main` | Integrado | 23/12 | 5 |
| #44 | `feat/backend/modulo-08-despachos` → `main` | Integrado | 23/12 | 2 |
| #45 | `feat/backend/modulo-09-reportes` → `main` | Integrado | 23/12 | 4 |
| #46 | `feat/frontend/modulo-06-notificaciones` → `main` | Integrado | 29/12 | 1 |
| #47 | `feat/frontend/modulo-07-mantenimiento` → `main` | Integrado | 29/12 | 1 |
| #48 | `feat/frontend/modulo-08-despachos` → `main` | Integrado | 29/12 | 1 |
| #49 | `feat/frontend/modulo-09-reportes` → `main` | Integrado | 29/12 | 3 |

## 5. Historial de cambios por PR

### PR #1 · `ht01-entorno-y-estandares` (integrado sin commit de fusión)

| Commit | Fecha | Mensaje |
|---|---|---|
| `ded884e` | 17/12 | chore(backend): crear las nueve apps por capa y comprobar sus dependencias (HT01) |
| `63628e5` | 17/12 | chore(frontend): estructura de features y límites de lint (HT01) |
| `bad8ba8` | 17/12 | docs(skills): codigo-legible, desarrollar-modulo y entrega por comandos git |
| `28ac98c` | 17/12 | docs(plan): plan de desarrollo por módulo y AGENTS.md al día |

### PR #2 · `modulo-01-cuentas`

| Commit | Fecha | Mensaje |
|---|---|---|
| `557dc44` | 17/12 | feat(db): usuarios propios, sin tablas externas ni monto de compra (RNF17, ADR-18) |
| `805d8bd` | 17/12 | chore: reconocer requisitos retirados y vehículos en catalogos (B8) |
| `bdddc8e` | 17/12 | docs(modulos): ficha de M01 aprobada; sin correo, RF22 retirado y rutas definidas |
| `8f4050c` | 17/12 | docs: decisiones cerradas salvo el despliegue en la nube (ADR-18, B6, B8) |
| `2dd5d6b` | 17/12 | docs: Reestructuracion de los modulos en base al plan de trabajo |
| `f65090c` | 17/12 | docs(plan): plan por modulo completo, parte B (backend) y parte F (frontend), con carpeta de avance |
| `ef6060d` | 17/12 | docs(db): parametro bloqueo_duracion_min y referencias HU01 en los scripts del D07 |
| `0668fe1` | 17/12 | feat(cuentas): modelos Usuario y Rol iguales al D07 (HU01 CA2.2, RF02) |
| `8d3ea26` | 17/12 | chore(db): comparar el esquema con el D07 y aplicar permisos por tabla |

### PR #34 · `feat/frontend/modulo-02-catalogos`

| Commit | Fecha | Mensaje |
|---|---|---|
| `5951f42` | 17/12 | docs(git): una sola definicion de ramas feat/backend y feat/frontend y commits sin coautor |
| `69098d3` | 17/12 | feat(core): plantilla de casos de uso, errores, eventos, permisos y repositorio base |
| `55f9654` | 17/12 | feat(cuentas): reglas de sesion y usuarios con sus casos de uso (HU01 CA1.1 a CA3.4) |
| `c0481e6` | 17/12 | feat(cuentas): API de sesion y usuarios con OpenAPI (HU01 CA1.1 a CA3.4) |
| `00fe4bd` | 17/12 | test(cuentas): coleccion de Postman 01 cuentas con 37 solicitudes |
| `c8d77f0` | 17/12 | docs(plan): cierre del modulo 1-B, formato de respuestas y pendientes |
| `7f4d489` | 19/12 | docs(arquitectura): ADR-19, servicios por tema, reglas/ y common/, con skills y hoja de avance |
| `5804595` | 19/12 | refactor(cuentas): servicios por tema en funciones, reglas/ y common/ (HU01 CA1.1 a CA3.4) |
| `7b9c61f` | 19/12 | feat(catalogos-usuarios): frontend del módulo 1, inicio de sesión y usuarios (HU01 CA1.1 a CA3.4) |
| `fa30a4d` | 21/12 | docs(arquitectura): ADR-21, frontend al estilo de pantallas del mockup |
| `a739453` | 21/12 | refactor(frontend): núcleo, piezas compartidas y estilos base (ADR-21) |
| `9e0678d` | 21/12 | refactor(auth): inicio de sesión, cambio de clave y usuarios |
| `6b20774` | 21/12 | feat(frontend): piezas comunes de W30 y W31 y validador de enteros (HU01 CA4.2 CA6.2) |
| `6811414` | 21/12 | feat(catalogos): pantallas de catálogos y parámetros (HU01 CA4.1 a CA4.4, CA6.1 y CA6.2) |
| `50e8f0d` | 21/12 | docs(avance): módulo 2-F, descripción del PR y pendiente P-07 |
| `dfba529` | 21/12 | docs(Avance): Plan de Avance |

### PR #36 · `feat/backend/modulo-02-catalogos`

| Commit | Fecha | Mensaje |
|---|---|---|
| `b99a7bd` | 21/12 | docs(arquitectura): ADR-20, Backend reformulado |
| `394fe9f` | 21/12 | refactor(cuentas): Aplicando principios SOLID  sin cambiar la API (ADR-20) |
| `928c314` | 21/12 | feat(catalogos): catálogos, parámetros, talleres y vehículos (HU01 CA4.1-CA6.3, HU05 CA1.1-CA1.3, HU07 CA5.1 CA5.3) |
| `50f87c8` | 21/12 | chore(postman): carpeta 02 · catalogos con 40 solicitudes |
| `44a7960` | 21/12 | docs(avance): hoja del módulo 2-B y descripción del PR |
| `2b0add0` | 21/12 | docs: integrar la documentación del backend del módulo 2 (HU01) |

### PR #37 · `feat/backend/modulo-03-auditoria`

| Commit | Fecha | Mensaje |
|---|---|---|
| `c6d0f36` | 21/12 | fix(catalogos): eventos de parámetros y del primer Administrador aptos para auditoría (HU09 CA1.1) |
| `080e563` | 21/12 | feat(auditoria): auditar cada operación y consultar la auditoría (HU09 CA1.1 a CA4.3) |
| `7f3ef3e` | 21/12 | test(auditoria): carpeta de Postman de auditoría (HU09) |
| `0fb1380` | 21/12 | docs(skills): ajustar skills y AGENTS.md al código actual |
| `c41728d` | 21/12 | docs(avance): módulo 3-B, decisiones y pendientes (HU09) |

### PR #38 · `feat/frontend/modulo-03-auditoria`

| Commit | Fecha | Mensaje |
|---|---|---|
| `777b0ff` | 21/12 | fix(auditoria): referencia legible, nombre corto y valores anteriores en cada registro (HU09 CA4.2) |
| `ab8123f` | 21/12 | feat(auditoria): pantalla W28 de auditoría (HU09 CA4.1 a CA4.3) |
| `e512221` | 21/12 | fix(auth): cambio de contraseña en una sola columna (HU01 CA3.4) |
| `5a60b06` | 21/12 | style(frontend): formato con Prettier y menú partido en dos archivos |
| `7b56f01` | 21/12 | docs(skills): piezas visuales nuevas y Prettier en el cierre de un módulo |
| `8713a8a` | 21/12 | docs(avance): módulo 3-F y cierre de los módulos 1 a 3 (HU09) |

### PR #39 · `feat/backend/modulo-04-pedidos`

| Commit | Fecha | Mensaje |
|---|---|---|
| `2b8f4e2` | 21/12 | docs(pedidos): registrar las decisiones del módulo 4 (HU02) |
| `7058bce` | 21/12 | fix(cuentas): filtrar los usuarios activos cuando llega is_active=1 (HU01 CA2.3) |
| `64d748f` | 21/12 | feat(pedidos): registrar, corregir, anular y consultar pedidos (HU02 CA1.1) |
| `a463fa2` | 21/12 | test(pedidos): carpeta 04 de Postman (HU02) |
| `c54bc03` | 21/12 | docs(avance): hoja del módulo 4 y descripción del PR del backend (HU02) |

### PR #40 · `feat/frontend/modulo-04-pedidos`

| Commit | Fecha | Mensaje |
|---|---|---|
| `c516ef7` | 21/12 | fix(layout): dejar fija la barra inferior en el teléfono (HU02) |
| `dbae792` | 21/12 | feat(pedidos): guardar borradores sin conexión y enviarlos una sola vez (HU02 CA3.1) |
| `2437b2a` | 21/12 | feat(pedidos): pantallas de pedidos de la unidad minera (HU02 CA8.1) |
| `f8562c8` | 21/12 | docs(avance): cerrar el módulo 4 (HU02) |

### PR #41 · `feat/backend/modulo-05-atencion`

| Commit | Fecha | Mensaje |
|---|---|---|
| `bcffe15` | 21/12 | docs(atencion): registrar las rutas y decisiones del módulo 5 (HU04 CA3.3) |
| `ba014d7` | 21/12 | refactor(pedidos): compartir los eventos del pedido con la atención (HU04) |
| `ca1d23b` | 21/12 | feat(cuentas): ofrecer las personas activas para elegir responsable (HU04 CA2.1) |
| `5829326` | 21/12 | feat(atencion): atender los pedidos en la oficina (HU03 CA1.1, HU04 CA1.1) |
| `203029d` | 21/12 | test(atencion): carpeta 05 de Postman (HU04) |
| `69998a9` | 21/12 | docs(avance): hoja del módulo 5 y descripción del PR del backend (HU04) |

### PR #42 · `feat/frontend/modulo-05-atencion`

| Commit | Fecha | Mensaje |
|---|---|---|
| `76e9f23` | 21/12 | style(frontend): ajustar las piezas globales para las pantallas de la oficina (HU04) |
| `7e59324` | 21/12 | feat(atencion): pantallas de atención de la oficina (HU03 CA1.1, HU04 CA1.1) |
| `f289f9a` | 21/12 | docs(avance): cerrar el módulo 5 (HU04) |

### PR #43 · `feat/backend/modulo-07-mantenimiento`

| Commit | Fecha | Mensaje |
|---|---|---|
| `9959ccc` | 22/12 | feat(notificaciones): avisar en la bandeja y con Web Push (HU08 CA1.1, CA2.1) |
| `cb3f26a` | 22/12 | feat(pedidos): alertar por pedidos fuera de plazo con tareas programadas (HU08 CA3.1, CA3.2) |
| `8b5a0db` | 22/12 | docs(avance): cerrar el backend del módulo 6 (HU08) |
| `921be6c` | 22/12 | feat(mantenimiento): seguir los equipos en mantenimiento (HU07 CA1.1, CA2.1, CA6.1) |
| `aafa62c` | 22/12 | docs(avance): cerrar el backend del módulo 7 (HU07) |

### PR #44 · `feat/backend/modulo-08-despachos`

| Commit | Fecha | Mensaje |
|---|---|---|
| `7787d1c` | 22/12 | feat(despachos): despachar con guía y confirmar la recepción (HU05 CA2.1, HU06 CA1.1) |
| `f616c81` | 22/12 | docs(avance): cerrar el backend del módulo 8 (HU05, HU06) |

### PR #45 · `feat/backend/modulo-09-reportes`

| Commit | Fecha | Mensaje |
|---|---|---|
| `9b4a062` | 23/12 | feat(reportes): indicadores, reportes y exportación a Excel (HU10 CA1.1, CA2.1, CA3.1) |
| `c1fdc68` | 23/12 | feat(common): conectar los módulos 6 a 9 con los anteriores (HU05 CA2.3, HU06 CA3.1, HU09 CA3.1) |
| `b9431d4` | 23/12 | test(postman): carpetas 06 a 09 de la colección (HU08, HU07, HU05, HU10) |
| `dd4d65c` | 23/12 | docs(avance): cerrar el backend del módulo 9 (HU10) |

### PR #46 · `feat/frontend/modulo-06-notificaciones`

| Commit | Fecha | Mensaje |
|---|---|---|
| `c7309f0` | 29/12 | feat(notificaciones): bandeja, contador y activación de avisos (HU08 CA1.4, CA2.1) |

### PR #47 · `feat/frontend/modulo-07-mantenimiento`

| Commit | Fecha | Mensaje |
|---|---|---|
| `fdad608` | 29/12 | feat(mantenimiento): pantallas de mantenimiento (HU07 CA1.1, CA8.1) |

### PR #48 · `feat/frontend/modulo-08-despachos`

| Commit | Fecha | Mensaje |
|---|---|---|
| `2a1ba10` | 29/12 | feat(despachos): pantallas de despacho, guía y recepción (HU05 CA3.1, HU06 CA1.1) |

### PR #49 · `feat/frontend/modulo-09-reportes`

| Commit | Fecha | Mensaje |
|---|---|---|
| `2c3627b` | 29/12 | feat(reportes): inicio del Administrador, reportes y búsqueda (HU10 CA1.1, CA2.1, HU09 CA3.1) |
| `102440f` | 29/12 | feat(frontend): rutas, permisos y estilos compartidos de los módulos 6 a 9 (HU05, HU07, HU10) |
| `d865f93` | 29/12 | docs(avance): cerrar los módulos 6 a 9 (HU10) |

### Commits que llegaron a `main` sin un PR propio

| Commit | Fecha | Mensaje |
|---|---|---|
| `f58a49e` | 17/12 | Inicializar Proyecto Gestion de Requerimientos Minero |
