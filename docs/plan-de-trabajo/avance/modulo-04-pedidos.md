# Módulo 4 · `pedidos`

| Campo | Valor |
|---|---|
| Carpeta del backend | `backend/apps/pedidos/` |
| Frontend | `frontend/src/app/features/pedidos/` y `frontend/src/app/offline/` |
| Casos de uso | CU-02.1 a CU-02.8, CU-01.5 (CA5.1, CA5.2) y CU-09.2 (pedidos e ítems) |
| Pantallas | W02, W05, W06, W07, W08, W32 y W33 |
| Ramas | `feat/backend/modulo-04-pedidos` (parte B) y `feat/frontend/modulo-04-pedidos` (parte F) |
| Estado | ✅ Partes B y F verificadas en Docker (21/12/2026) |

## Parte B · Backend

| Paso | Estado | Fecha |
|---|---|---|
| B0 · Preparación | ✅ Ficha | 21/12/2026 |
| B1 · Datos | ✅ Seis tablas del D07 y `contador_correlativo` | 21/12/2026 |
| B2 · Reglas | ✅ Pruebas primero, estados, casos de uso y eventos | 21/12/2026 |
| B3 · API y Postman | ✅ Carpeta «04 · pedidos» (33 solicitudes) | 21/12/2026 |
| B4 · Validación | ✅ Pruebas, ruff, legibilidad y Newman contra Docker en verde | 21/12/2026 |

### Rutas (`/api/v1/`)

| Ruta | Qué hace |
|---|---|
| `GET` y `POST /pedidos/` | Lista (20 por página; filtros `buscar`, `estado`, `tipo`, `mios`, `en_curso`, `con_consulta`) y registro. Repetir el mismo `uuid_cliente` devuelve 200 con el pedido ya creado |
| `GET /pedidos/{codigo}/` | Detalle con sus ítems, consultas y las acciones que puede hacer quien lo mira |
| `POST /pedidos/{codigo}/agregar-items/` y `/anular/` | Agregar ítems y anular el pedido |
| `GET /pedidos/{codigo}/historial/` | Línea de tiempo (CU-09.2) |
| `PATCH /items/{id}/`, `POST …/anular/`, `POST …/responder/` | Corregir, anular y responder una consulta |
| `GET /items/{id}/historial/` y `/foto/` | Historial del ítem y su fotografía, solo con sesión |

### Cómo funciona, por capas

| Archivo | Qué hace |
|---|---|
| `models/` (6 archivos) | `pedido`, `pedido_item`, `consulta_item`, `pedido_lectura` y los dos historiales, iguales al D07 |
| `common/models.py`, `common/correlativo.py` | El contador y el código `PED-AAAA-NNNNN`, entregado por la función del D07 (RN18) |
| `repositories/repositorios.py` | Consultas de solo lectura; `bloquear_…` usa `FOR UPDATE` antes de comparar la versión |
| `services/registro.py` | Registrar, también a nombre de otro, sin duplicar por `uuid_cliente` |
| `services/edicion.py`, `anulacion.py`, `consultas.py` | Corregir y agregar, anular, responder |
| `services/estados.py`, `estado_pedido.py` | Transiciones del ítem (D03 §8.1) y estado calculado del pedido (§8.3) |
| `services/validadores.py`, `fotos.py` | Las reglas con el mensaje de su criterio; peso y formato de la foto |
| `services/historial.py`, `linea_de_tiempo.py`, `_eventos.py` | Historial en la misma transacción y eventos para la auditoría |
| `services/acciones.py` | Qué botones puede ver cada usuario, con las mismas reglas que los servicios |
| `parsers.py` | Un pedido con fotos llega como `multipart/form-data` |
| `serializers/`, `views/`, `urls.py`, `filters.py`, `permissions.py` | La entrada y salida HTTP; sin `DELETE` (RN19) |

### Lo que cambió en módulos anteriores

| Cambio | Por qué |
|---|---|
| `common/filtros.py` (`FiltroSiNo`) en pedidos y en usuarios | La aplicación envía `?is_active=1` y el filtro de la librería lo ignoraba: «solo activos» del módulo 1 no filtraba |

### Verificación (21/12/2026)

| Qué | Resultado |
|---|---|
| Pruebas del backend en Docker | 337 pasan, 98 % de cobertura |
| `ruff check`, `ruff format`, `makemigrations --check` | Sin problemas |
| Esquema OpenAPI | 0 avisos |
| Tablas frente a los scripts del D07 | Iguales; solo falta la llave de `despacho_id`, que llega con el módulo 8 (P-10) |
| Colección de Postman completa (Newman contra Docker) | 131 solicitudes y 205 comprobaciones, 0 fallos |

## Parte F · Frontend

| Paso | Estado | Fecha |
|---|---|---|
| F1 · Acceso a la API | ✅ `PedidosApiService`, `ListasDelPedidoApiService` y `models/pedido.model.ts` | 21/12/2026 |
| F2 · Pantallas | ✅ Cinco páginas, sus piezas, sin conexión y sus pruebas | 21/12/2026 |
| F3 · Recorrido | ✅ Contra la API en Docker, a 375, 768 px y escritorio | 21/12/2026 |
| F4 · Validación | ✅ ESLint, Prettier, Karma, legibilidad y estilos en verde | 21/12/2026 |

### Qué hay en cada carpeta

| Carpeta o archivo | Qué hace |
|---|---|
| `features/pedidos/data-access/` | Las llamadas de pedidos e ítems y las tres listas del formulario |
| `features/pedidos/reglas/` | El formulario y cómo se escribe cada dato en cada pantalla |
| `features/pedidos/pages/` | `inicio-mina` (W02, W32), `nuevo-pedido` (W05, W33), `borradores` (W06), `pedidos` (W07) y `detalle-pedido` (W08) |
| `features/pedidos/ui/` | Formulario y detalles del ítem, tablas, resumen, línea de tiempo, consultas, diálogos y paneles |
| `offline/` | Borradores en IndexedDB, envío idempotente, sincronización al volver la señal y el service worker de Background Sync |
| `core/sesion/sesion-recordada.service.ts` | Quién usó el teléfono la última vez, para abrir sin señal (ADR-22) |
| `styles/componentes/_pedido.scss` | Las piezas nuevas: tarjetas para elegir, bloque de ítem, línea de tiempo, consultas y barra de acciones |

### Verificación (21/12/2026)

| Qué | Resultado |
|---|---|
| Karma | 230 pasan, 87,8 % de líneas |
| ESLint y Prettier | Limpios |
| Compilación de producción | Sin errores; genera `sw-pedidos.js` |
| `validar_legibilidad.py` y `validar_estilos.py` | 0 problemas |
| Recorrido | Inicio, nuevo pedido con sugerencia y foto, detalle, corregir, responder una consulta, lista, y un borrador que se envió una sola vez al volver la señal |

Sin probar: el envío con la aplicación cerrada (Background Sync) y la apertura sin señal en un teléfono (el service worker no corre en el servidor de desarrollo), y HU02 CA1.6 (cinco ítems en menos de tres minutos), que se mide con usuarios.

## Decisiones tuyas (21/12/2026)

| Pregunta | Respuesta |
|---|---|
| Ruta para descargar la foto de un ítem | Se agrega `GET /items/{id}/foto/` |
| Quién puede ser el solicitante | Cualquier usuario activo |
| Listas necesarias sin conexión | Se guardan unidades, frentes y categorías ([ADR-22](../../arquitectura/adr/ADR-22-listas-del-pedido-sin-conexion.md)) |
| «Guardar borrador» con señal | Espera a que el usuario lo envíe |

## Decisiones que tomé y conviene que revises

| N.º | Decisión | Por qué |
|---|---|---|
| 1 | El teléfono recuerda nombre, perfil y cargo del último usuario | Sin eso no se puede abrir la aplicación sin señal; no guarda la sesión ni la contraseña (ADR-22) |
| 2 | Los filtros `en_curso` y `con_consulta` y el campo `consultas_pendientes` | Los necesita el inicio de la unidad minera (W02) |
| 3 | Un ítem «No enviado» no se anula al anular el pedido | Ya tiene decisión registrada |
| 4 | La fecha de un borrador se compara con el día en que se creó en el teléfono | Un pedido guardado ayer para ayer no debe rechazarse al sincronizar |
| 5 | Los campos usan el estilo de Material (etiqueta dentro del borde) | Es el campo de todo el sistema; el prototipo la dibuja encima |
| 6 | «Nuevo pedido» del encabezado se oculta en el teléfono | La barra inferior ya lo tiene (W32) |

## Lo que queda para otros módulos (P-09 y P-10)

- **Módulo 5:** «Pedido por llamada» (W14) y la bandeja de la oficina.
- **Módulo 6:** los avisos y el push.
- **Módulos 7 y 8:** «Por recibir», los equipos y los responsables del inicio (W02).
- **Módulo 9:** «Exportar».

## Cómo probarlo

1. `make migrate` crea las tablas.
2. Entrar con un usuario de la Unidad minera: inicio, «Nuevo pedido», «Pedidos», detalle.
3. Sin señal (en las herramientas del navegador, «Offline»): enviar un pedido lo deja en «Borradores»; al volver la señal sale solo.
4. Postman con Newman: el comando está en [postman/README.md](../../../postman/README.md).

## Commits

Rama `feat/backend/modulo-04-pedidos`: documentación y decisiones, filtro de sí/no, la app `pedidos` y la carpeta de Postman. Rama `feat/frontend/modulo-04-pedidos`: sin conexión y sesión, la feature y sus estilos, los arreglos compartidos y esta hoja.
