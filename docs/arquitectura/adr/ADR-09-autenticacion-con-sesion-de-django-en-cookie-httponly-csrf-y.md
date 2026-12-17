# ADR-09 · Autenticación con sesión de Django en cookie httpOnly, CSRF y bloqueo por intentos

> Basada en el D06 §14, **confirmada y ajustada por el usuario el 17/12/2026** (ADR-18). Índice: [README.md](README.md).

| **Estado**                 | Aceptada (17/12/2026), con los ajustes del ADR-18 |
|----------------------------|----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| **Contexto**               | Se requiere vencimiento por inactividad, bloqueo al quinto intento y que la SPA se sirva desde el mismo dominio que la API (RNF10, RNF22).                                                                                             |
| **Decisión**               | Sesión de Django en cookie httpOnly, Secure y SameSite=Lax, con vencimiento deslizante; token CSRF. El bloqueo al quinto intento usa los campos `intentos_fallidos` y `bloqueado_hasta` del propio usuario (no django-axes), con desbloqueo por el Administrador o tras 30 minutos. Sin recuperación por correo: el Administrador restablece la contraseña y el usuario la cambia al ingresar (ADR-18). |
| **Alternativas evaluadas** | Tokens JWT (SimpleJWT) en el navegador: el token queda expuesto a scripts y su revocación y vencimiento por inactividad son más complejos. Inicio de sesión con Google: no todos los usuarios de mina tienen cuenta y no es requisito. |
| **Consecuencias**          | Más seguro y simple en el mismo dominio; el service worker debe pedir el token CSRF antes de enviar borradores.                                                                                                                        |
| **Requerimientos**         | RNF10, RNF22                                                                                                                                                                                                                           |
| **Historias**              | HU01                                                                                                                                                                                                                                   |
