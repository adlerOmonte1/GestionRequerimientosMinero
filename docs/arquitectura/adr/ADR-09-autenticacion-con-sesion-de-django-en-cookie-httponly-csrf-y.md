# ADR-09 · Autenticación con sesión de Django en cookie httpOnly, CSRF y bloqueo por intentos

> Copia fiel del D06 §14. Índice: [README.md](README.md).

| **Estado**                 | Propuesta – pendiente de confirmar por el usuario                                                                                                                                                                                      |
|----------------------------|----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| **Contexto**               | Se requiere vencimiento por inactividad, bloqueo al quinto intento y que la SPA se sirva desde el mismo dominio que la API (RNF10, RNF22).                                                                                             |
| **Decisión**               | Sesión de Django en cookie httpOnly, Secure y SameSite=Lax, con vencimiento deslizante; token CSRF; django-axes para contar intentos y bloquear; recuperación de contraseña por correo.                                                |
| **Alternativas evaluadas** | Tokens JWT (SimpleJWT) en el navegador: el token queda expuesto a scripts y su revocación y vencimiento por inactividad son más complejos. Inicio de sesión con Google: no todos los usuarios de mina tienen cuenta y no es requisito. |
| **Consecuencias**          | Más seguro y simple en el mismo dominio; el service worker debe pedir el token CSRF antes de enviar borradores.                                                                                                                        |
| **Requerimientos**         | RNF10, RNF22                                                                                                                                                                                                                           |
| **Historias**              | HU01                                                                                                                                                                                                                                   |
