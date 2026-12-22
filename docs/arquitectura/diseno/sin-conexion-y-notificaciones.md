# Sin conexión y notificaciones

> Copia fiel de [D06 11. VISTA DE SINC](../../expediente/D06-documento-arquitectura.md). Desde el 21/12/2026 se aplican además: las listas guardadas del [ADR-22](../adr/ADR-22-listas-del-pedido-sin-conexion.md) y qué borradores se envían solos ([CU-02.3](../../modulos/M02-registro-pedidos/casos-de-uso/CU-02.3-guardar-borradores-sin-conexion-y-enviarlos-sin-du.md)).

## 11. VISTA DE SINCRONIZACIÓN SIN CONEXIÓN

Esta vista describe cómo se registra un pedido en la unidad minera cuando no hay señal y cómo llega una sola vez al servidor cuando la señal vuelve (RF08, RNF06).

![Figura 6. Secuencia del envío idempotente de un pedido registrado sin señal.](../../expediente/img/D06/figura-06-secuencia-del-envio-idempotente-de-un-pedido-regist.png)

Figura 6. Secuencia del envío idempotente de un pedido registrado sin señal.

*Fuente: elaboración propia – F06-secuencia-offline.drawio*

### 11.1. Reglas

- Solo se guardan sin conexión los pedidos nuevos (borradores). Atender, despachar, recibir o anular requiere conexión, porque dependen del estado actual en el servidor.
- El uuid_cliente se genera en el celular al crear el borrador y no cambia en los reintentos.
- El servidor responde 201 la primera vez y 200 con el mismo pedido si el uuid_cliente ya existe; nunca crea un segundo pedido.
- Para enviar desde el service worker, primero se pide un token CSRF a /api/v1/sesion/csrf/ y luego se hace el POST con la cookie de sesión.
- El borrador se borra del celular solo después de una respuesta 200 o 201. Ante 401 se conserva y se pide iniciar sesión; ante 400 queda marcado para que el usuario lo corrija.
- Sin Background Sync (Safari en iPhone), el mismo envío se ejecuta al abrir la aplicación o al detectar el evento «online».

## 12. VISTA DE NOTIFICACIONES

Esta vista describe cómo un cambio de estado se convierte en una notificación en el celular, cómo se evita que dos usuarios cambien el mismo registro a la vez y qué pasa si el push falla.

![Figura 7. Secuencia de un cambio de estado con auditoría, notificación y control de concurrencia.](../../expediente/img/D06/figura-07-secuencia-de-un-cambio-de-estado-con-auditoria-noti.png)

Figura 7. Secuencia de un cambio de estado con auditoría, notificación y control de concurrencia.

*Fuente: elaboración propia – F07-secuencia-notificaciones.drawio*

### 12.1. Reglas

- Cada notificación se guarda primero en la tabla notificacion (bandeja interna, RF42) y después se envía por Web Push. Si el push falla, el usuario la ve al abrir la aplicación.
- El envío push ocurre solo después de confirmar la transacción (transaction.on_commit), para no avisar de un cambio que se revirtió.
- Las claves VAPID se generan una vez por entorno; el navegador registra su suscripción en suscripcion_push (endpoint y claves) al aceptar el permiso.
- Respuestas 404 o 410 del servicio push desactivan la suscripción; otros errores dejan la notificación pendiente y la tarea programada la reintenta cada 5 minutos, hasta 3 veces.
- En iPhone el usuario debe agregar la aplicación a la pantalla de inicio desde Safari; la pantalla de notificaciones explica cómo hacerlo (RNF15).
- No se usan WebSocket: las pantallas abiertas consultan la bandeja cada 60 segundos solo mientras están visibles.
