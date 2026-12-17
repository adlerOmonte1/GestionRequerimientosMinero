# ADR-06 · Notificaciones con Web Push (VAPID) y bandeja interna, sin WebSocket

> Copia fiel del D06 §14. Índice: [README.md](README.md).

| **Estado**                 | Aceptada                                                                                                                                                                                                                                             |
|----------------------------|------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| **Contexto**               | La oficina debe enterarse de los pedidos y la mina de los despachos aunque la aplicación esté cerrada (RF41–RF43, RNF15).                                                                                                                            |
| **Decisión**               | Web Push estándar con claves VAPID y la biblioteca pywebpush; cada notificación se guarda en la bandeja antes de enviarse; las pantallas abiertas consultan la bandeja cada 60 segundos.                                                             |
| **Alternativas evaluadas** | WebSocket con Django Channels y Redis: solo sirve con la aplicación abierta y agrega un servidor más. Firebase Cloud Messaging directo: dependencia de Google y no cubre Safari igual. Mensajes por WhatsApp o SMS: costo y datos fuera del sistema. |
| **Consecuencias**          | Sin costo por mensaje; depende de los servicios push de Google y Apple. En iPhone requiere instalar la PWA.                                                                                                                                          |
| **Requerimientos**         | RNF15                                                                                                                                                                                                                                                |
| **Historias**              | HU08                                                                                                                                                                                                                                                 |
