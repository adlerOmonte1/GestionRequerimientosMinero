# Seguridad

> Copia de [D06 13. SEGURIDAD](../../expediente/D06-documento-arquitectura.md). **Ajuste del 17/12/2026 (ADR-18):** no hay recuperación por enlace ni correo; el Administrador restablece la contraseña con una clave temporal que el usuario cambia al ingresar. El bloqueo usa `intentos_fallidos` y `bloqueado_hasta` del propio usuario.

## 13. SEGURIDAD

| **Amenaza o necesidad**            | **Control**                                                                                                                                              | **RNF**   |
|------------------------------------|----------------------------------------------------------------------------------------------------------------------------------------------------------|-----------|
| Robo de datos en tránsito          | HTTPS obligatorio con Let's Encrypt, redirección de HTTP a HTTPS y encabezado HSTS.                                                                      | RNF09     |
| Robo de contraseñas                | Hash PBKDF2 de Django (o Argon2), política de longitud mínima, recuperación por enlace de un solo uso con vencimiento de 1 hora.                         | RNF10     |
| Ataque de fuerza bruta             | Bloqueo de la cuenta al quinto intento fallido; desbloqueo por el administrador o tras 30 minutos.                                                       | RNF22     |
| Sesión abandonada en un celular    | Cookie de sesión httpOnly, Secure y SameSite=Lax; vencimiento por inactividad configurable (propuesto: 8 horas en celular de mina por el uso en turnos). | RNF22     |
| Acceso a funciones de otro perfil  | Permisos de DRF por perfil y por objeto en cada vista; los guards de Angular no se consideran control de seguridad.                                      | RNF11     |
| Falsificación de peticiones (CSRF) | Token CSRF de Django en todas las peticiones que modifican datos.                                                                                        | RNF09     |
| Inyección SQL y XSS                | ORM con consultas parametrizadas; plantillas de Angular que escapan el contenido; política de seguridad de contenido en Nginx.                           | RNF19     |
| Archivos maliciosos                | Solo imágenes JPEG, PNG o WebP de hasta 1 MB, verificadas en el servidor y servidas sin ejecución.                                                       | RNF05     |
| Alteración del historial           | Auditoría solo de inserción, protegida con permisos de base de datos.                                                                                    | RNF12     |
| Datos personales de conductores    | Visibles solo para Oficina y Administrador; registro de consulta y baja lógica; aviso de privacidad.                                                     | RNF13     |
| Exposición del servidor            | Firewall con solo los puertos 22, 80 y 443; SSH con llave y sin contraseña; PostgreSQL sin puerto público; actualizaciones automáticas de seguridad.     | RNF08, 09 |
| Pérdida de claves                  | Secretos solo en variables de entorno y en los secretos de GitHub; rotación si una persona deja el proyecto.                                             | RNF16     |
