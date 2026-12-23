# Módulo 6 · `notificaciones`

| Campo | Valor |
|---|---|
| Carpeta del backend | `backend/apps/notificaciones/`, las alertas en `backend/apps/pedidos/` y las tareas en `infra/cron/` |
| Frontend | `frontend/src/app/notificaciones-push/` y la W25 en `features/reportes-bandeja/` |
| Casos de uso | CU-08.1, CU-08.2 y CU-08.3 |
| Pantallas | W25 y el aviso para activar las notificaciones |
| Ramas | `feat/backend/modulo-06-notificaciones` (parte B) y `feat/frontend/modulo-06-notificaciones` (parte F) |
| Estado | ✅ Partes B y F verificadas en Docker (22/12/2026) |

## Parte B · Backend

| Paso | Estado | Fecha |
|---|---|---|
| B0 · Preparación | ✅ Cuatro decisiones tuyas | 21/12/2026 |
| B1 · Datos | ✅ `notificacion` y `suscripcion_push` | 22/12/2026 |
| B2 · Reglas | ✅ Avisos, Web Push, alertas por plazo y tareas programadas | 22/12/2026 |
| B3 · API y Postman | ✅ Carpeta «06 · notificaciones» (25 solicitudes) | 22/12/2026 |
| B4 · Validación | ✅ Pruebas, ruff, legibilidad, documentación y Newman en verde | 22/12/2026 |

Las pruebas de este módulo se escribieron después del código, no antes: Docker Desktop estuvo colgado desde la noche del 21/12 y no se podían ver en rojo.

### Rutas (`/api/v1/`)

| Ruta | Qué hace |
|---|---|
| `GET /notificaciones/` | La bandeja propia, de la más reciente a la más antigua; `?leida=false` da el contador |
| `POST /notificaciones/{id}/leida/`, `…/marcar-todas/` | Marcar como leídas |
| `POST /suscripciones-push/` | Registrar el navegador que recibe los avisos |
| `GET /suscripciones-push/clave-publica/` | La clave que el navegador necesita para suscribirse |

### Cómo funciona

1. Un caso de uso publica su evento, con los implicados en `para_avisar`.
2. `notificaciones` arma el título y el mensaje (`services/mensajes.py`) y guarda una fila por destinatario, sin contar al autor, en la misma transacción.
3. Al confirmarse la operación, envía el Web Push. Si el navegador ya no existe (404 o 410) se desactiva; ante otra falla, `reintentar_push` lo intenta tres veces más.
4. Cada 5 minutos `alertas_por_plazo` (en `pedidos`) publica `AlertaPedido` por lo que venció; `notificaciones` no la repite.

### Lo que cambió en módulos anteriores

| Cambio | Por qué |
|---|---|
| `EventoDominio` suma `para_avisar` y `se_audita` | `notificaciones` no puede consultar otras apps; una alerta no cambia registros |
| Los servicios de `pedidos` y `atencion` dicen a quién implica cada operación | Para avisar solo a quien corresponde |
| La imagen de `api` instala `cron` y hay un servicio `cron` en `docker-compose.yml` | ADR-11; corre también los postergados (P-13) |

### Verificación (22/12/2026)

| Qué | Resultado |
|---|---|
| Pruebas del backend en Docker | 453 pasan, 98 % de cobertura |
| `ruff check`, `ruff format`, `makemigrations --check` | Sin problemas |
| `validar_legibilidad.py`, `validar_estilos.py`, `validar_docs.py` | 0 problemas |
| Colección de Postman completa (Newman, base recién creada) | 197 solicitudes y 286 comprobaciones, 0 fallos |
| Web Push contra un servidor local de prueba | Cuerpo cifrado, firma VAPID, TTL de un día y desactivación con 410 |
| Contenedor `cron` | Las tres tareas corren con el entorno del contenedor, en hora de Lima |
| Tablas frente a los scripts del D07 | Iguales, salvo `statement_timestamp()` en vez de `now()` y las llaves a `despacho` y `orden_mantenimiento`, que aún no existen |

Sin probar: la llegada de un aviso a un teléfono real (necesita las pantallas, HTTPS y claves VAPID).

## Parte F · Frontend

| Paso | Estado | Fecha |
|---|---|---|
| F1 · Acceso a la API | ✅ `NotificacionesApiService` y `models/notificacion.model.ts` | 22/12/2026 |
| F2 · Pantallas | ✅ W25, activar los avisos (con la guía de iPhone), contador de la campana y del menú | 22/12/2026 |
| F3 · Recorrido | ✅ Contra la API de Docker, a 360, 768 y 1280 px | 22/12/2026 |
| F4 · Validación | ✅ Pruebas, ESLint, Prettier, legibilidad, estilos y compilación | 22/12/2026 |

Las pruebas de la parte F también se escribieron después del código.

### Cómo funciona

| Archivo | Qué hace |
|---|---|
| `notificaciones-push/data-access/` | La bandeja, marcar como leída y registrar el navegador |
| `notificaciones-push/activacion-de-avisos.service.ts` y `banda-activar-avisos/` | Pide el permiso del navegador y suscribe el teléfono (CU-08.1 CA1.4) |
| `notificaciones-push/contador-de-avisos.service.ts` | Cuenta lo no leído cada 60 s, solo con la pestaña a la vista (P-16) |
| `features/reportes-bandeja/pages/notificaciones/` | La W25: agrupada por día, con filtro de no leídas |
| `offline/sw-pedidos.js` | Muestra el aviso que llega y abre su registro al tocarlo |

En el recorrido se corrigió un defecto propio: el número de la campana no se veía porque faltaban en `styles/_material.scss` los temas de `mat-badge`, `mat-checkbox` y `mat-progress-spinner`.

## Decisiones tuyas (21/12/2026)

| Pregunta | Respuesta |
|---|---|
| Aviso de consulta, no envío y postergación | Al solicitante del pedido |
| Aviso de la respuesta a una consulta | A quien preguntó |
| Clave pública para suscribirse | Nueva ruta `GET /suscripciones-push/clave-publica/` |

## Decisiones que tomé y conviene que revises

| N.º | Decisión | Por qué |
|---|---|---|
| 1 | El plazo de alerta se cuenta desde el registro del pedido o del ítem | Un ítem agregado después no nace vencido |
| 2 | «Sin leer» y «sin decisión» son dos condiciones: una alerta por cada una | CA3.5 |
| 3 | La alerta, marcar como leído y suscribirse no se auditan | No cambian pedidos ni datos del negocio (RF44) |
| 4 | El servidor solo acepta direcciones de aviso públicas y con https | Evita que alguien lo haga escribir en la red interna |
| 5 | El push se envía en la misma solicitud, con 3 s de espera por navegador | Sin agregar una cola de trabajos; con muchos teléfonos convendría una |

## Pendiente

- P-15: al cerrar sesión el teléfono sigue suscrito; lo decides tú.
- P-16: la consulta del contador renueva la sesión mientras la pestaña está a la vista; lo decides tú.
- Sin probar: un aviso que llegue a un teléfono real (necesita HTTPS y claves VAPID en `.env`).

## Cómo probarlo

1. `make build && make up && make migrate` (la imagen de la API cambió).
2. `make test` y la carpeta «06 · notificaciones» de Postman: el comando está en [postman/README.md](../../../postman/README.md).
3. `docker compose logs cron` para ver las tareas.
4. En pantalla: entra con cualquier perfil, toca la campana y «Activar notificaciones».
5. Para recibir avisos reales: `docker compose exec api python manage.py generar_claves_vapid`, copiar las tres líneas a `.env` y `docker compose up -d`.
