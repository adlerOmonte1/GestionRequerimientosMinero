# API REST (D08 §6 y §3.3)

> Las rutas detalladas son una **propuesta pendiente de confirmar por el usuario** (D08 §11, punto 1). Prefijo: `/api/v1/`. Convenciones: [convenciones.md](../estructura/convenciones.md).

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
| `GET y POST /despachos/ · GET /despachos/{codigo}/` | RegistrarDespacho y consulta | Oficina; Mina solo hacia la oficina | RF24, RF25, HU05 CA2.6 | M04 |
| `GET /despachos/{codigo}/guia/` | GenerarGuia | Oficina, Mina | RF26 | M04 |
| `POST /despachos/{codigo}/confirmar-salida/` | ConfirmarSalida (ajuste de la salida) | Quien registró, Oficina | HU05 CA2.8 | — |
| `POST /despachos/{codigo}/recepcion/` | ConfirmarRecepcion, GenerarReposicion | Sede de destino | RF29–RF31 | M05 |
| `POST /despachos/{codigo}/anular/` | AnularDespacho | Quien registró, Oficina, Administrador | RF54 | M04 |
| `GET y POST /vehiculos/ · GET /vehiculos/{id}/historial/` | RegistrarVehiculoConConductor y consulta | Oficina | RF27, RF28 | M04 |
| `GET y POST /ordenes/ · GET /ordenes/{codigo}/` | ReportarFalla y consulta | Mina reporta; Oficina gestiona | RF32–RF34 | M06 |
| `POST /ordenes/{codigo}/cambiar-etapa/` | CambiarEtapaOrden | Oficina; Mina en las etapas marcadas (mina) | RF35, RF37 | M06 |
| `POST /ordenes/{codigo}/dar-de-baja/` | DarDeBajaEquipo | Oficina | RF38 | M06 |
| `GET /ordenes/{codigo}/tiempos/` | ConsultarTiempos | Oficina, Administrador | RF39 | M06 |
| `GET y POST /equipos/ · GET /equipos/ubicacion/ · GET /equipos/{id}/historial/` | RegistrarEquipo y consultas | Oficina, Mina | RF32, RF40 | M06 |
| `GET /notificaciones/ · POST /notificaciones/{id}/leida/` | Bandeja de notificaciones | Todos | RF42 | M07 |
| `POST /suscripciones-push/` | Registrar la suscripción del navegador | Todos | RF41 | M07 |
| `GET /sesion/csrf/ · POST /sesion/iniciar/ · POST /sesion/cerrar/ · POST /sesion/recuperar-clave/` | Sesión | Todos | RF01, RF04 | M01 |
| `GET, POST y PATCH /usuarios/ · POST /usuarios/{id}/desactivar/ · POST /usuarios/{id}/restablecer-clave/` | Administración de usuarios | Administrador | RF03 | M01 |

*Los catálogos y parámetros (HU01), la auditoría (RF47) y los reportes (HU10) se exponen como listados y filtros de solo lectura o de mantenimiento simple bajo /catalogos/, /auditoria/ y /reportes/, con la paginación de 20 registros del D06 §7.4. Las rutas de catálogos se definirán con sus pantallas en el Sprint 1.*

## Errores de negocio (D08 §3.3)

| **Error de negocio**  | **Código HTTP** | **Cuándo ocurre**                                                                                                    | **Qué hace el frontend**           |
|-----------------------|-----------------|----------------------------------------------------------------------------------------------------------------------|------------------------------------|
| ValidacionNegocio     | 400             | Falta un dato obligatorio o se rompe una regla del D03 (por ejemplo, una cantidad enviada mayor que la de la línea). | Muestra el mensaje junto al campo. |
| SinPermiso            | 403             | El perfil del usuario no puede hacer la operación (RNF11).                                                           | Muestra un aviso.                  |
| TransicionNoPermitida | 409             | La máquina de estados no admite el evento en el estado actual.                                                       | Recarga el registro y avisa.       |
| ConflictoVersion      | 409             | Otro usuario cambió el registro después de que este lo vio (RN22).                                                   | Recarga el registro y avisa.       |

*ManejadorErrores convierte cada error de negocio en una respuesta JSON con un mensaje en español, como pide el D06 §7.4. Los errores 401 (sesión vencida) y 404 los produce Django REST Framework.*

