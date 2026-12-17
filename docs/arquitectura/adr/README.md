# Registro de decisiones de arquitectura (ADR)

> Copia fiel de [D06 14. REGISTRO](../../expediente/D06-documento-arquitectura.md). Las que dicen «Propuesta – pendiente» esperan la confirmación del usuario; ver [pendientes](../../pendientes.md).

## 14. REGISTRO DE DECISIONES DE ARQUITECTURA (ADR)

Cada ADR registra el contexto que obligó a decidir, la decisión, las alternativas evaluadas y sus consecuencias. Las decisiones aceptadas ya constan en los documentos anteriores; las propuestas esperan la confirmación del usuario.

## Índice

Un archivo por decisión. Para una nueva, copia el formato (Estado, Contexto, Decisión, Alternativas, Consecuencias, Requerimientos, Historias) con el número siguiente.

| ADR | Decisión | Estado |
|---|---|---|
| [ADR-01](ADR-01-estilo-de-arquitectura-monolito-modular-con-spa-api-rest-y-b.md) | Estilo de arquitectura: monolito modular con SPA, API REST y base de datos | Aceptada |
| [ADR-02](ADR-02-backend-con-django-5-2-lts-y-django-rest-framework-organizad.md) | Backend con Django 5.2 LTS y Django REST Framework organizado en capas y patrones | Aceptada |
| [ADR-03](ADR-03-frontend-angular-como-spa-pwa-con-modulos-por-funcionalidad.md) | Frontend Angular como SPA/PWA con módulos por funcionalidad y carga diferida | Aceptada |
| [ADR-04](ADR-04-postgresql-16-con-esquema-propio-pedidos-compatible-con-la-b.md) | PostgreSQL 16 con esquema propio «pedidos», compatible con la base de la tesis | Aceptada |
| [ADR-05](ADR-05-trabajo-sin-conexion-limitado-a-borradores-en-indexeddb-con.md) | Trabajo sin conexión limitado a borradores en IndexedDB con envío idempotente por uuid_cliente | Aceptada |
| [ADR-06](ADR-06-notificaciones-con-web-push-vapid-y-bandeja-interna-sin-webs.md) | Notificaciones con Web Push (VAPID) y bandeja interna, sin WebSocket | Aceptada |
| [ADR-07](ADR-07-auditoria-solo-de-insercion-escrita-en-la-misma-transaccion.md) | Auditoría solo de inserción, escrita en la misma transacción y protegida en la base | Aceptada |
| [ADR-08](ADR-08-control-de-concurrencia-optimista-con-campo-version.md) | Control de concurrencia optimista con campo version | Aceptada |
| [ADR-09](ADR-09-autenticacion-con-sesion-de-django-en-cookie-httponly-csrf-y.md) | Autenticación con sesión de Django en cookie httpOnly, CSRF y bloqueo por intentos | Propuesta – pendiente de confirmar por el usuario |
| [ADR-10](ADR-10-autorizacion-por-perfil-verificada-siempre-en-el-servidor.md) | Autorización por perfil verificada siempre en el servidor | Aceptada |
| [ADR-11](ADR-11-tareas-programadas-con-cron-y-comandos-de-gestion-de-django.md) | Tareas programadas con cron y comandos de gestión de Django | Propuesta – pendiente de confirmar por el usuario |
| [ADR-12](ADR-12-contenedores-con-docker-compose-identicos-en-local-y-en-prod.md) | Contenedores con Docker Compose idénticos en local y en producción | Propuesta – pendiente de confirmar por el usuario |
| [ADR-13](ADR-13-hospedaje-en-un-servidor-virtual-vps-de-bajo-costo.md) | Hospedaje en un servidor virtual (VPS) de bajo costo | Propuesta – pendiente de confirmar por el usuario |
| [ADR-14](ADR-14-respaldo-diario-con-pg-dump-copia-cifrada-fuera-del-servidor.md) | Respaldo diario con pg_dump, copia cifrada fuera del servidor y prueba de restauración | Propuesta – pendiente de confirmar por el usuario |
| [ADR-15](ADR-15-correo-de-recuperacion-de-contrasena-por-smtp-de-un-servicio.md) | Correo de recuperación de contraseña por SMTP de un servicio transaccional | Propuesta – pendiente de confirmar por el usuario |
| [ADR-16](ADR-16-fotos-comprimidas-en-el-navegador-y-guardadas-en-un-volumen.md) | Fotos comprimidas en el navegador y guardadas en un volumen del servidor | Aceptada |
| [ADR-17](ADR-17-calidad-y-documentacion-openapi-con-drf-spectacular-y-ci-con.md) | Calidad y documentación: OpenAPI con drf-spectacular y CI con GitHub Actions | Propuesta – pendiente de confirmar por el usuario |
