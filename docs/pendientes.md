# Pendientes y decisiones

Registro de lo que falta decidir y de lo que ya se decidió fuera del expediente firmado. Al **17/12/2026 solo queda un punto abierto**: el despliegue en la nube.

## Único punto abierto: despliegue en la nube

Se decide al ejecutar el despliegue (HT03, Sprint 5), según el presupuesto que asigne la empresa. Nada del desarrollo depende de esto: en local todo corre con Docker.

| Punto | Fuente | Propuesta del expediente |
|---|---|---|
| Proveedor y plan del servidor en la nube | D03 §13 punto 5, D06 §17 punto 1, ADR-13 | DigitalOcean Basic 2 GiB; alternativas en [despliegue.md](arquitectura/infraestructura/despliegue.md) §10.3 |
| Dominio | D06 §17 punto 2 | Dominio .com propio de la empresa |
| Destino de la copia externa de los respaldos | D06 §17 punto 3, ADR-14 | Carpeta de Google Drive de la empresa, con copia cifrada |

## Cómo se trata lo que surja

| Tema | Regla (decidida el 17/12/2026) |
|---|---|
| Flujo paso a paso de los casos de uso (antes B6) | El expediente no lo tiene. Se escribe en la sección «Flujo paso a paso» de cada caso de uso **al implementarlo** (paso B0 o B2 de su módulo), solo con lo que el usuario y el personal confirman en el trabajo real. Nunca se inventa |
| Ajustes que aparecen al programar junto al personal | Se registran en `docs/` en el momento (skill `actualizar-docs`) y se codifican. No hace falta esperar al expediente |
| Expediente firmado | No se actualiza por cada cambio: se **consolida por lotes** cuando el autor lo decide, salvo un cambio grande. Mientras tanto manda `docs/` fuera de `docs/expediente/` |
| Algo que la documentación no resuelve | Se anota en este archivo y se pregunta al usuario (AGENTS.md) |

## Decisiones de esta base

| N.º | Punto | Decisión | Dónde quedó |
|---|---|---|---|
| B1 | Versiones | Python 3.12, Node.js 20, Angular 17.3 (las del sistema de ingresos de mineral, para una integración futura). Django 5.2 LTS (ADR-02) | [tecnologias.md](arquitectura/estructura/tecnologias.md) |
| B2 | Biblioteca de componentes | Angular Material 17.3 y CDK con tema propio (D05 §6 y §10); componentes y pantallas como base, no como techo | [interfaces-frontend.md](arquitectura/diseno/interfaces-frontend.md) |
| B3 | Pruebas y estilo | Backend: pytest-django, pytest-cov, factory-boy y ruff. Frontend: Karma y Jasmine, ESLint y Prettier | [tecnologias.md](arquitectura/estructura/tecnologias.md) |
| B4 | Exportar a Excel (RF53) | openpyxl 3.1 | [tecnologias.md](arquitectura/estructura/tecnologias.md) |
| B5 | Contenido de `postman/` | Colección por historia, entorno local, archivos de prueba y cargas masivas con Newman | [postman/README.md](../postman/README.md) |
| B6 | Flujo paso a paso de los casos de uso | Ver «Cómo se trata lo que surja» | Esta página |
| B7 | Bibliotecas de apoyo y entornos | django-environ, django-filter, Pillow, idb; settings y requirements por entorno | [guía del entorno](arquitectura/infraestructura/guia-entorno-desarrollo.md) |
| B8 | Dónde viven vehículos y choferes | En la app `catalogos`: son información consolidada que no cambia de un día para otro. Se registran en el momento desde el propio despacho (CU-05.1 CA1.4, RN14), sin pasar por la pantalla de catálogos. `despachos` puede usar `catalogos` | [estructura-monorepo.md](arquitectura/estructura/estructura-monorepo.md) |
| B9 | Usuarios, correo, autenticación y bloqueo | Sistema **independiente** (RNF17): usuarios propios en `pedidos.usuario` y `pedidos.rol`, con los campos del sistema de ingresos de mineral; sin correo (el Administrador restablece la contraseña); sesión de Django en cookie; bloqueo con los campos del usuario | [ADR-18](arquitectura/adr/ADR-18-usuarios-propios-del-sistema-sin-correo.md), [ficha de M01](modulos/M01-acceso-usuarios-catalogos/ficha-de-implementacion.md) |

Forma de trabajo (17/12/2026): desarrollo módulo por módulo, un módulo por carpeta de app, completo: primero el backend hasta Postman (parte B) y luego el frontend (parte F), en pasos con puerta ([plan](plan-de-trabajo/plan-de-desarrollo-por-modulo.md)); el agente entrega los comandos git para copiar y el autor los ejecuta.

## Decisiones del expediente cerradas (17/12/2026)

| Origen | Punto | Decisión |
|---|---|---|
| D03 §13.1, D07 §15.6 | Monto de lo comprado (RF22) | **No se registra.** RF22 y CU-04.7 retirados; sin columna `monto_compra` |
| D03 §13.2 | Costo de la reparación de un equipo | **No se registra** (el taller no lo informa) |
| D03 §13.3, D06 §17.7, D07 §15.5 | Plazos de alerta y de sesión | 30 minutos para pedidos urgentes, 3 horas para regulares, 8 horas de inactividad de sesión; configurables (RF50) |
| D03 §13.4 | Nombre legal de la empresa | **CONSTRUCCION Y MINERIA E.I.R.L.TDEA** (CONSMIN E.I.R.L.TDEA), como figura en el expediente; ver [glosario](glosario.md#razón-social) |
| D06 §17.4 | Servicio de correo | No se usa (ADR-15 rechazada, ADR-18) |
| D06 §17.5 | Autenticación | Sesión de Django en cookie con CSRF (ADR-09 aceptada) |
| D06 §17.6 | Herramientas de operación | cron, Docker Compose, GitHub Actions y monitoreo externo gratuito (ADR-11, ADR-12 y ADR-17 aceptadas) |
| D07 §15.1, §15.2 | Usuarios y roles | Tablas propias; el Administrador crea y edita los usuarios (ADR-18) |
| D07 §15.3 | Clase de cada tipo de vehículo | Camioneta y Otro: MENOR; Volquete y Camión: MAYOR |
| D07 §15.4 | Frentes o áreas | Campamento, Cocina, Frente de trabajo y Maquinaria; se completan al cargar los datos reales |
| D07 §15.7 | Proveedor de una compra | Texto libre opcional; lo ya escrito se ofrece como sugerencia (CU-04.3 CA3.3), sin catálogo |
| D08 §11.1 | Rutas de la API | Aceptadas, con el código como identificador de pedidos, despachos y órdenes; completadas el 17/12/2026 ([API](arquitectura/api/README.md)) |
| D08 §11.2 | Reactivación de ítems postergados (RN10) | Comando `reactivar_postergados` a las 00:05 de Lima |
| D08 §11.3 | Suscripción push | `POST /api/v1/suscripciones-push/` |
| D08 §11.4 | Nombres de los eventos de las máquinas de estado | comprar, stock, postergar, no_enviar, despachar, recibir, faltar y demás del D08 |
| D08 §11.5 | Ajuste de la salida (HU05 CA2.8) | Acción `confirmar-salida` mientras no haya recepciones |
| D08 §11.6 | Puntos abiertos del D06 y el D07 | Cerrados, salvo el despliegue en la nube |

## Documentos del expediente que necesitan una versión nueva

Se actualizarán en un lote consolidado (ver «Cómo se trata lo que surja»). Mientras tanto, cada documento afectado lleva un aviso al inicio.

| Documento | Qué cambia |
|---|---|
| D03 | RF04 sin recuperación por correo; RF22 retirado; §13 cerrado salvo el punto 5 |
| D04 | HU01: CA2.1, CA2.2 y CA3.4 ajustados, CA3.1 a CA3.3 retirados. HU04: funcionalidad 7 (CU-04.7) retirada; totales 49 funcionalidades, 202 criterios y 186 puntos |
| D06 | ADR-04 (base independiente), ADR-09 y ADR-11, 12, 13, 14 y 17 aceptadas, ADR-15 rechazada, ADR-18 nueva; §9, §13 y §17 |
| D07 | Tablas `pedidos.usuario` y `pedidos.rol` propias; sin `usuario_perfil`, sin script 01 y sin columna `monto_compra`; §15 cerrado |
| D08 | §4.1: `despachos` puede usar `catalogos` (B8); §6: rutas completadas; §10: clases `Usuario` y `Rol`; §11 cerrado |

## Pendientes que quedaron marcados en el código (`# PENDIENTE`)

| N.º | Dónde | Qué falta | Cuándo |
|---|---|---|---|
| P-01 | `config/settings/base.py`, `services/autenticacion.py` | Los 5 intentos, los 30 minutos de bloqueo y los 480 de sesión siguen fijos en la configuración (marcados `# PENDIENTE: P-01`). El D06 §13 los pone en `parametro_sistema`, que ya existe desde el módulo 2 con `leer_parametro`. Falta decidir cómo los lee `cuentas`, que no puede importar `catalogos` (D08 §4.1): permitir esa dependencia o pasar la lectura por `common` | Decisión del autor; después, en el módulo que la acompañe |
| P-02 | `common/red.py` | La IP de la auditoría sale de `REMOTE_ADDR`. Detrás del proxy del servidor hay que leer `X-Forwarded-For`, solo de proxies de confianza | HT03 · despliegue |
| ~~P-03~~ | `apps/auditoria/services/auditoria.py` | **Resuelto en el módulo 3 (21/12/2026).** `evento_auditoria.entidad_id` es obligatorio; un intento con un usuario que no existe se guarda con `entidad_id = 0` («no hay registro») y el nombre intentado en `valores_nuevos`. No cambia ninguna tabla | — |
| P-04 | `frontend/src/app/models/*.model.ts` | Las interfaces TypeScript se escriben a mano en `models/`, como en la tesis (ADR-21); el D06 §8.3 las quiere generadas del OpenAPI. Falta elegir un generador y agregarlo a `tecnologias.md` | Antes del módulo 4, cuando haya muchos modelos |
| P-05 | `frontend/src/app/features/auth/reglas/intentos.ts` | «Le quedan N intentos» (D05 W01) se cuenta en el navegador. Si el servidor devolviera los intentos restantes sería exacto; hoy no los devuelve para no revelar si el usuario existe | Si el autor lo pide |
| ~~P-06~~ | `frontend/angular.json` | **Resuelto (21/12/2026, ADR-21).** Con la estructura de la tesis la carga inicial pesa 373 kB (100 kB transferidos), bajo el presupuesto de aviso de 500 kB | — |
| P-07 | `frontend/src/app/features/catalogos/reglas/parametros.ts` | La W31 muestra solo los dos plazos de alerta, como el prototipo del D05. Los otros cuatro parámetros de la tabla (inactividad de la sesión, intentos y duración del bloqueo, tamaño de la foto) no se muestran porque el sistema todavía no los lee de la tabla (P-01): cambiarlos no tendría efecto. Propuesta: agregarlos a la W31, en una segunda tarjeta, cuando P-01 se resuelva | Al resolver P-01 |
| ~~P-08~~ | `apps/auditoria` y W28 | **Resuelto (21/12/2026).** La W28 muestra los filtros del prototipo (Buscar, Usuario, Entidad) más Acción, Desde y Hasta, que exige CA4.1. La columna «Referencia» muestra el código, el usuario afectado o el nombre: los catálogos guardan el nombre junto a cada cambio. Los registros anteriores a este ajuste siguen mostrando `#id` | — |
| ~~P-09~~ | Módulo 5 · W10 y W14 | **Resuelto (21/12/2026).** El autor aprobó `GET /usuarios/opciones/` (id, nombre, cargo y perfil de los usuarios activos, solo Oficina) para elegir responsables y solicitante, y el filtro `mis_encargos` en `GET /items/` para la W12 ([API](arquitectura/api/README.md)) | — |
| P-10 | `apps/pedidos` | Lo que CU-02 pide y depende de módulos posteriores: la bandeja de la oficina (CA1.1, CA7.1; módulo 5), los avisos y el push (hechos en el módulo 6), `historial_estado_item.despacho_id` sin llave foránea hasta que exista `despacho`, y la función SQL `calcular_estado_pedido`, que consulta `despacho_detalle` (módulo 8) | Módulos 5 y 8 |
| ~~P-11~~ | HU04 CA3.3 | **Resuelto (21/12/2026).** El D08 no tenía una ruta para sugerir proveedores; el autor aprobó `GET /items/proveedores/` | — |
| ~~P-12~~ | HU04 CA4.1 (RN06) | **Resuelto (21/12/2026).** «Dos líneas ligadas al ítem original»: la línea original se queda con la primera parte y nace una línea nueva con el saldo (`item_origen_id`, `DIVISION_PARCIAL`), igual que al despachar menos (RN23). Ambas muestran el vínculo (CA4.2) | — |
| ~~P-14~~ | HU08 CU-08.1 | **Resuelto (21/12/2026).** Los diagramas decían «la unidad minera» y «la oficina» sin precisar a quién: el autor decidió que la consulta, el no envío y la postergación avisan al solicitante del pedido, y la respuesta a quien preguntó. Aprobó además `GET /suscripciones-push/clave-publica/` ([CU-08.1](modulos/M07-notificaciones-alertas/casos-de-uso/CU-08.1-recibir-notificaciones-push.md)) | — |
| P-15 | HU08 CU-08.1 (RF41) | Al cerrar sesión, el teléfono sigue suscrito a los avisos de quien salió hasta que otra persona inicie sesión y active las notificaciones en él. Ningún documento pide desactivar la suscripción al salir ni hay ruta para hacerlo. Propuesta: `DELETE` lógico de la suscripción al cerrar sesión, si se comparten teléfonos | Lo decide el autor |
| P-16 | ADR-06, RNF22 | La campana vuelve a contar los avisos cada 60 s. Como la sesión se renueva con cada petición, una pantalla abierta y visible no vence por inactividad a las 8 horas. Con la pestaña oculta no consulta y sí vence. Propuesta: aceptarlo; si se quiere el vencimiento estricto, que esa consulta no renueve la sesión | Lo decide el autor |
| P-17 | HU07 (módulo 7) | Decisiones tomadas al construir sin parar (22/12/2026), **por confirmar**: (a) ruta `GET /ordenes/{codigo}/foto/`, como la de los ítems; (b) el W23 pide fecha y hora de la falla y el D07 guarda solo la fecha: se pide la fecha; (c) `equipo` no tiene frente ni área: se le llama «tipo marca modelo · código»; (d) con un tercero responsable, «quien lo encargó» es quien lo registra (el D07 admite uno de los dos responsables); (e) los tiempos incluyen «Espera en la unidad minera», como el W24, además de las cinco etapas del CA7.1; (f) el costo estimado del W24 no se muestra (D03 §13.2) | Lo decide el autor |
| P-18 | HU05, HU06 (módulo 8) | Decisiones tomadas al construir sin parar (22/12/2026), **por confirmar**: (a) la unidad minera también consulta `GET /vehiculos/`, sin DNI ni teléfono, porque CA2.6 le permite despachar; (b) el conductor se elige entre los conductores habituales de los vehículos (no hay ruta de choferes); (c) la guía es un JSON que la aplicación dibuja en A4 e imprime con el navegador, sin biblioteca de PDF; (d) la reposición se pide con `POST /despachos/{codigo}/recepcion/` y `reponer`; (e) los avisos del despacho van a toda la sede (tabla del CU-08.1); (f) se puede confirmar la recepción por partes; (g) lo recibido en menor cantidad marcado como conforme queda como faltante (RN24); (h) el Administrador consulta vehículos y su historial, sin registrarlos, porque su menú del D05 §5.1 incluye «Vehículos» | Lo decide el autor |
| P-19 | HU10, CU-09.3 (módulo 9) | Decisiones tomadas al construir sin parar (22/12/2026), **por confirmar**: (a) los mockups W04 y W27 rotulan I2 a I6 de otra forma que el D02 §12; como CA2.1 pide las fórmulas del D02, se usan sus códigos y nombres (I2 es el tiempo de atención, I3 la decisión oportuna, I4 los ítems conformes, I6 la recepción confirmada); (b) la W27 no dibuja el selector de reporte ni el rango de fechas libre: se agregan para CA1.1 y CA1.3; (c) I3 cuenta todos los pedidos enviados en el periodo, también los anulados y los que aún están dentro del plazo; la primera decisión es comprar, stock, postergar, no enviar o consultar; (d) I6 cuenta los despachos recibidos por completo; (e) I7 promedia las órdenes que volvieron a operar, sin las abiertas ni las dadas de baja; (f) los reportes leen los modelos con el ORM: las migraciones no crean `v_pedido_resumen`; (g) la búsqueda (W26) usa los listados de pedidos, despachos, órdenes y vehículos con más filtros, sin una ruta nueva; los vehículos no se exportan; (h) en el Excel los tiempos van en horas y el periodo en el nombre del archivo | Lo decide el autor |
| P-20 | HU02 CA4.2, CA4.3 y CA5.2 | **Contradicción detectada en las pruebas (30/12/2026), por decidir.** CA4.3 dice que el solicitante ve un pedido registrado por la oficina «con las mismas acciones», pero CA4.2 (RN20) lo marca leído al registrarlo y CA5.2 prohíbe editar los ítems de un pedido leído. El sistema sigue CA4.2: el solicitante puede agregar y anular, no editar. Propuesta: ajustar la redacción de CA4.3 | Antes de la aceptación con usuarios |
| ~~P-13~~ | HU04 CA6.3 (RN10) | **Resuelto (22/12/2026).** El servicio `cron` de `docker-compose.yml` corre `reactivar_postergados` a las 00:05 y, cada 5 minutos, `alertas_por_plazo` y `reintentar_push` (`infra/cron/`) | — |

## Deuda técnica registrada

Se atiende más adelante; no bloquea el desarrollo.

| N.º | Deuda | Por qué existe | Cuándo se paga |
|---|---|---|---|
| DT-01 | Angular 17 y Node.js 20 ya no tienen soporte oficial | Se eligieron para coincidir con el sistema de ingresos de mineral (B1) | Al actualizar ambos sistemas juntos o al integrarlos |
| DT-02 | El sistema de ingresos de mineral usa Django 5.0 y este, Django 5.2 LTS | ADR-02 fija 5.2 | Al integrarlos |
