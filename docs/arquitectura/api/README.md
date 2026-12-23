# API REST (D08 §6 y §3.3)

> Rutas aceptadas por el usuario el 17/12/2026 (D08 §11, punto 1), con las que se agregaron ese día para catálogos, bandeja, historial, auditoría, reportes y notificaciones. `/sesion/recuperar-clave/` se retiró (ADR-18). Prefijo: `/api/v1/`. Convenciones: [convenciones.md](../estructura/convenciones.md).

| Método y ruta | Caso de uso del diseño | Perfiles | Origen | Módulo |
|---|---|---|---|---|
| `GET /pedidos/ · GET /pedidos/{codigo}/` | Consulta (solo lectura) | Mina, Oficina, Administrador | RF13, RF46 | M02, M08 |
| `POST /pedidos/` | RegistrarPedido | Mina; Oficina a nombre del solicitante | RF05–RF09 | M02 |
| `POST /pedidos/{codigo}/leido/` | MarcarLeido | Oficina | RF15 | M03 |
| `POST /pedidos/{codigo}/agregar-items/` | EditarItem (ítems nuevos) | Solicitante | RF10 | M02 |
| `POST /pedidos/{codigo}/anular/` | AnularPedido | Solicitante, quien registró, Administrador | RF11, RN11 | M02 |
| `PATCH /items/{id}/` | EditarItem | Solicitante, antes de la lectura | RF10 | M02 |
| `POST /items/{id}/decidir/` | DecidirAtencionItem | Oficina | RF16, RF19–RF21 | M03 |
| `POST /items/{id}/asignar/` | AsignarResponsables | Oficina | RF17, RN05 | M03 |
| `POST /items/{id}/marcar-comprado/` | MarcarComprado | Oficina | RF18 | M03 |
| `POST /items/{id}/revertir/` | RevertirDecision | Oficina | RN25 | M03 |
| `POST /items/{id}/reevaluar/` | ReevaluarNoEnviado | Oficina | RF20 | M03 |
| `POST /items/{id}/responder/` | Responder la consulta | Mina | RF12 | M02 |
| `POST /items/{id}/anular/` | AnularItem | Solicitante, quien registró, Administrador | RF11, RN11 | M02 |
| `GET /items/{id}/foto/` | Descargar la foto de un ítem, solo con sesión (ADR-16; aceptada el 21/12/2026) | Todos | RF05, RNF05 | M02 |
| `GET y POST /despachos/ · GET /despachos/{codigo}/` | RegistrarDespacho y consulta | Oficina; Mina solo hacia la oficina | RF24, RF25, HU05 CA2.6 | M04 |
| `GET /despachos/{codigo}/guia/` | GenerarGuia | Oficina, Mina | RF26 | M04 |
| `POST /despachos/{codigo}/confirmar-salida/` | ConfirmarSalida (ajuste de la salida) | Quien registró, Oficina | HU05 CA2.8 | — |
| `POST /despachos/{codigo}/recepcion/` | ConfirmarRecepcion, GenerarReposicion | Sede de destino | RF29–RF31 | M05 |
| `POST /despachos/{codigo}/anular/` | AnularDespacho | Quien registró, Oficina, Administrador | RF54 | M04 |
| `GET y POST /vehiculos/ · GET /vehiculos/{id}/historial/` | RegistrarVehiculoConConductor y consulta | Oficina; Administrador consulta; Mina solo lista, sin DNI ni teléfono (P-18) | RF27, RF28 | M04 |
| `GET y POST /ordenes/ · GET /ordenes/{codigo}/` | ReportarFalla y consulta | Mina reporta; Oficina gestiona | RF32–RF34 | M06 |
| `POST /ordenes/{codigo}/cambiar-etapa/` | CambiarEtapaOrden | Oficina; Mina en las etapas marcadas (mina) | RF35, RF37 | M06 |
| `POST /ordenes/{codigo}/dar-de-baja/` | DarDeBajaEquipo | Oficina | RF38 | M06 |
| `GET /ordenes/{codigo}/tiempos/` | ConsultarTiempos | Oficina, Administrador | RF39 | M06 |
| `GET /ordenes/{codigo}/foto/` | Descargar la foto de la falla, solo con sesión (ADR-16; como la de los ítems, P-17) | Todos | RF32, RNF05 | M06 |
| `GET y POST /equipos/ · GET /equipos/ubicacion/ · GET /equipos/{id}/historial/` | RegistrarEquipo y consultas | Oficina, Mina | RF32, RF40 | M06 |
| `GET /notificaciones/ · POST /notificaciones/{id}/leida/ · POST /notificaciones/marcar-todas/` | Bandeja de notificaciones | Todos | RF42 | M07 |
| `POST /suscripciones-push/` | Registrar la suscripción del navegador | Todos | RF41 | M07 |
| `GET /suscripciones-push/clave-publica/` | Clave pública VAPID que el navegador necesita para suscribirse (aprobada el 21/12/2026) | Todos | RF41 | M07 |
| `GET /sesion/csrf/ · POST /sesion/iniciar/ · POST /sesion/cerrar/ · GET /sesion/actual/ · POST /sesion/cambiar-clave/` | Sesión, usuario actual y cambio de la clave temporal | Todos | RF01, RF02, RF04 | M01 |
| `GET, POST y PATCH /usuarios/ · POST /usuarios/{id}/desactivar/ · POST /usuarios/{id}/activar/ · POST /usuarios/{id}/restablecer-clave/` | Administración de usuarios | Administrador | RF03, RF04 | M01 |
| `GET y POST /catalogos/{catalogo}/ · PATCH /catalogos/{catalogo}/{id}/ · POST /catalogos/{catalogo}/{id}/desactivar/ · POST /catalogos/{catalogo}/{id}/activar/` | Catálogos base: `unidades-medida`, `categorias-item`, `items`, `motivos-no-envio`, `frentes-area`, `tipos-equipo`, `tipos-vehiculo`, `talleres` | Todos leen; Administrador escribe (los talleres también los agrega la Oficina, CU-07.5 CA5.1). Lista los vigentes; `?incluir_inactivos=true` muestra también los desactivados y `?buscar=` busca sin mayúsculas ni tildes | RF48, RF49 | M01 |
| `GET /catalogos/parametros/ · PATCH /catalogos/parametros/{clave}/` | Parámetros de operación | Administrador | RF50 | M01 |
| `GET /pedidos/bandeja/` | Bandeja de pendientes de la oficina | Oficina | RF14 | M03 |
| `GET /items/?estado=NO_ENVIADO` (también `?mis_encargos=true`) | Listado de ítems atendidos: bandeja de no enviados (W13), «Mis encargos» (W12) y lo que está en almacén (W03) | Oficina | RF17, RF20 | M03 |
| `GET /items/proveedores/` | Proveedores ya escritos, para sugerirlos al marcar una compra (HU04 CA3.3) | Oficina | RF18 | M03 |
| `GET /usuarios/opciones/` (`?rol=OFICINA`) | Usuarios activos para elegir responsables (W10) o solicitante (W14): solo id, nombre, cargo y perfil | Oficina | RF17, RF09 | M03 |
| `GET /pedidos/{codigo}/historial/ · GET /items/{id}/historial/` | Línea de tiempo | Todos | RF45 | M08 |
| `GET /auditoria/ · GET /auditoria/{id}/` | Consulta de la auditoría | Administrador | RF47 | M08 |
| `GET /reportes/{tipo}/ · GET /reportes/indicadores/` (con `formato=xlsx` para exportar) | Reportes, indicadores y Excel | Administrador | RF51, RF52, RF53 | M09 |

> Las rutas `GET /items/proveedores/` y `GET /usuarios/opciones/` y el filtro `mis_encargos` no están en el D08: el autor los aprobó el 21/12/2026 al construir el módulo 5 ([pendientes](../../pendientes.md), P-09 y P-11).

**Cuerpos de despachos (módulo 8).** `POST /despachos/`: `sentido` (`HACIA_MINA`, `HACIA_OFICINA`), `vehiculo`, `chofer` (opcional: el habitual del vehículo), `fecha_hora_salida`, `numero_bultos`, `observacion`, `motivo_sin_carga`, `items` (`pedido_item_id`, `cantidad_enviada`) y `equipos` (códigos `MAN-…`). `POST /despachos/{codigo}/confirmar-salida/`: `version`, `fecha_hora_salida`. `POST /despachos/{codigo}/recepcion/`: `version` y `lineas` (`detalle`, `cantidad_recibida`, `estado_recepcion`, `comentario`), o bien `reponer` (id del ítem observado; responde 201). `POST /despachos/{codigo}/anular/`: `version`, `motivo`. El detalle trae `acciones` (`recibir`, `confirmar_salida`, `anular`) y cada línea, `puede_reponer`. `GET /despachos/` admite `estado` y `sentido`; `GET /vehiculos/{id}/historial/`, `desde` y `hasta`. La guía es un JSON que la aplicación dibuja en A4 e imprime con el navegador.

**Cuerpos de mantenimiento (módulo 7).** `POST /ordenes/`: `equipo`, `falla_observada`, `posible_causa`, `fecha_falla`, `detiene_operacion` y `foto` (con foto, `multipart/form-data`). `POST /ordenes/{codigo}/cambiar-etapa/`: `version`, `evento` (`entregar_al_taller`, `no_requiere_taller`, `recoger_del_taller` o `resolver_en_mina`), `comentario`, `taller_externo` y `responsable` (usuario) o `responsable_tercero` (nombre). `POST /ordenes/{codigo}/dar-de-baja/`: `version`, `motivo` y `responsable` o `responsable_tercero`. El detalle de la orden trae `acciones`, los eventos que puede registrar quien consulta. `GET /ordenes/` admite `situacion` (`abiertas`, `cerradas`), `estado` y `tipo_equipo`.

**Reportes y búsqueda (módulo 9).** `GET /reportes/indicadores/` y `GET /reportes/{tipo}/` admiten `desde` y `hasta` (AAAA-MM-DD); `tipo` es `pedidos-por-estado`, `tiempos-de-lectura-y-atencion`, `faltantes-por-despacho`, `despachos-por-vehiculo` o `tiempos-de-mantenimiento`. Los indicadores traen `indicadores` (I1 a I7: `valor` en segundos o de 0 a 100, `null` si no hay datos), `pedidos_enviados`, `pedidos_por_estado`, `pedidos_por_tipo` y `mantenimiento_por_etapa`; un reporte trae `titulo`, `columnas`, `filas` y `totales`. La búsqueda (CU-09.3) usa los listados: `GET /pedidos/`, `/despachos/` y `/ordenes/` admiten `buscar`, `codigo`, `desde`, `hasta`, `estado` y `descripcion`; pedidos y órdenes, además, `solicitante`; pedidos y despachos, `vehiculo` (placa). Con `formato=xlsx` cualquiera de esas rutas descarga el resultado completo en Excel, solo para el Administrador.

**Cuerpos de la atención (módulo 5).** Todos llevan la `version` que se vio.

| Ruta | Cuerpo |
|---|---|
| `POST /items/{id}/decidir/` | `opcion`: `COMPRAR` o `STOCK` (con `responsables`), `REEMPLAZO` (`sustituto`, `forma` `COMPRAR`\|`STOCK`, `responsables`), `CONSULTAR` (`pregunta`), `POSTERGAR` (`motivo_postergacion`, `fecha_prevista`), `NO_ENVIAR` (`motivo_no_envio`, `comentario`) o `PARCIAL` (`partes`: dos, cada una con `cantidad`, `opcion` y sus datos) |
| `POST /items/{id}/asignar/` | `responsables` (lista completa: reemplaza a la anterior) |
| `POST /items/{id}/marcar-comprado/` | `fecha_hora_compra` y `proveedor`, opcionales |
| `POST /items/{id}/revertir/` y `…/reevaluar/` | `comentario` |

*Los catálogos y parámetros (HU01), la auditoría (RF47) y los reportes (HU10) se exponen como listados y filtros de solo lectura o de mantenimiento simple bajo /catalogos/, /auditoria/ y /reportes/, con la paginación de 20 registros del D06 §7.4. Las rutas de catálogos se definirán con sus pantallas en el Sprint 1.*

## Errores de negocio (D08 §3.3)

| **Error de negocio**  | **Código HTTP** | **Cuándo ocurre**                                                                                                    | **Qué hace el frontend**           |
|-----------------------|-----------------|----------------------------------------------------------------------------------------------------------------------|------------------------------------|
| ValidacionNegocio     | 400             | Falta un dato obligatorio o se rompe una regla del D03 (por ejemplo, una cantidad enviada mayor que la de la línea). | Muestra el mensaje junto al campo. |
| SinPermiso            | 403             | El perfil del usuario no puede hacer la operación (RNF11).                                                           | Muestra un aviso.                  |
| TransicionNoPermitida | 409             | La máquina de estados no admite el evento en el estado actual.                                                       | Recarga el registro y avisa.       |
| ConflictoVersion      | 409             | Otro usuario cambió el registro después de que este lo vio (RN22).                                                   | Recarga el registro y avisa.       |

*ManejadorErrores convierte cada error de negocio en una respuesta JSON con un mensaje en español, como pide el D06 §7.4. Los errores 401 (sesión vencida) y 404 los produce Django REST Framework.*

## Formato de las respuestas (implementado en el módulo 1 · cuentas)

Toda respuesta de error tiene la misma forma, en español:

```json
{"error": "ValidacionNegocio", "mensaje": "El nombre de usuario ya está registrado.", "campo": "username"}
```

| Caso | HTTP | `error` | Notas |
|---|---|---|---|
| Regla de negocio | 400 | `ValidacionNegocio` | `campo` indica el campo del formulario, si lo hay |
| Formato del cuerpo (serializer) | 400 | `ValidacionNegocio` | `campos`: lista de problemas de cada campo |
| Sin sesión o sesión vencida | 401 | `NoAutenticado` | El frontend pide iniciar sesión |
| Perfil sin permiso, CSRF inválido o clave temporal sin cambiar | 403 | `SinPermiso` | |
| No existe | 404 | `NoEncontrado` | |
| Método no admitido (por ejemplo, `DELETE` de un usuario) | 405 | `MetodoNoPermitido` | |
| Transición o versión | 409 | `TransicionNoPermitida`, `ConflictoVersion` | |

Las rutas terminan en «/». Con una contraseña temporal (`debe_cambiar_clave`), la API solo admite `GET /sesion/actual/`, `POST /sesion/cambiar-clave/` y `POST /sesion/cerrar/` (CA3.4). `POST /usuarios/` y `POST /usuarios/{id}/restablecer-clave/` devuelven `clave_temporal` una sola vez.
