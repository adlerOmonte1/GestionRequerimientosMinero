# ADR-15 · Correo de recuperación de contraseña por SMTP de un servicio transaccional

> Copia del D06 §14. **Rechazada por el usuario el 17/12/2026** (ADR-18): el sistema no usa correo. Índice: [README.md](README.md).

| **Estado**                 | Rechazada (17/12/2026): sin correo, ver ADR-18 |
|----------------------------|---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| **Contexto**               | Se debe enviar el enlace de recuperación de contraseña (HU01) y avisos al administrador.                                                                                        |
| **Decisión**               | Servicio de correo transaccional con plan gratuito (por ejemplo, Brevo) configurado por SMTP con TLS y un remitente del dominio de la empresa. Servicio pendiente de confirmar. |
| **Alternativas evaluadas** | Gmail con contraseña de aplicación: gratuito, pero ligado a una cuenta personal y con límites de envío. Servidor de correo propio en el VPS: los correos suelen llegar a spam.  |
| **Consecuencias**          | Volumen muy bajo, dentro de planes gratuitos; requiere configurar los registros SPF y DKIM del dominio.                                                                         |
| **Requerimientos**         | RNF10                                                                                                                                                                           |
| **Historias**              | HU01                                                                                                                                                                            |
