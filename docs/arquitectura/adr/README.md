# Registro de decisiones de arquitectura (ADR)

> Copia fiel de [D06 14. REGISTRO](../../expediente/D06-documento-arquitectura.md). Todas están decididas al 17/12/2026; solo ADR-13 y ADR-14 esperan el proveedor y el destino de respaldos del despliegue ([pendientes](../../pendientes.md)).

## 14. REGISTRO DE DECISIONES DE ARQUITECTURA (ADR)

Cada ADR registra el contexto que obligó a decidir, la decisión, las alternativas evaluadas y sus consecuencias. Las decisiones aceptadas ya constan en los documentos anteriores; las propuestas esperan la confirmación del usuario.

## Índice

Un archivo por decisión. Para una nueva, copia el formato (Estado, Contexto, Decisión, Alternativas, Consecuencias, Requerimientos, Historias) con el número siguiente.

| ADR | Decisión | Estado |
|---|---|---|
| [ADR-01](ADR-01-estilo-de-arquitectura-monolito-modular-con-spa-api-rest-y-b.md) | Estilo de arquitectura: monolito modular con SPA, API REST y base de datos | Aceptada |
| [ADR-02](ADR-02-backend-con-django-5-2-lts-y-django-rest-framework-organizad.md) | Backend con Django 5.2 LTS y Django REST Framework organizado en capas y patrones | Aceptada |
| [ADR-03](ADR-03-frontend-angular-como-spa-pwa-con-modulos-por-funcionalidad.md) | Frontend Angular como SPA/PWA con módulos por funcionalidad y carga diferida | Aceptada |
| [ADR-04](ADR-04-postgresql-16-con-esquema-propio-pedidos-independiente.md) | PostgreSQL 16 con esquema propio «pedidos», independiente | Aceptada; modificada por ADR-18 |
| [ADR-05](ADR-05-trabajo-sin-conexion-limitado-a-borradores-en-indexeddb-con.md) | Trabajo sin conexión limitado a borradores en IndexedDB con envío idempotente por uuid_cliente | Aceptada |
| [ADR-06](ADR-06-notificaciones-con-web-push-vapid-y-bandeja-interna-sin-webs.md) | Notificaciones con Web Push (VAPID) y bandeja interna, sin WebSocket | Aceptada |
| [ADR-07](ADR-07-auditoria-solo-de-insercion-escrita-en-la-misma-transaccion.md) | Auditoría solo de inserción, escrita en la misma transacción y protegida en la base | Aceptada |
| [ADR-08](ADR-08-control-de-concurrencia-optimista-con-campo-version.md) | Control de concurrencia optimista con campo version | Aceptada |
| [ADR-09](ADR-09-autenticacion-con-sesion-de-django-en-cookie-httponly-csrf-y.md) | Autenticación con sesión de Django en cookie httpOnly, CSRF y bloqueo por intentos | Aceptada (17/12/2026), ajustada por ADR-18 |
| [ADR-10](ADR-10-autorizacion-por-perfil-verificada-siempre-en-el-servidor.md) | Autorización por perfil verificada siempre en el servidor | Aceptada |
| [ADR-11](ADR-11-tareas-programadas-con-cron-y-comandos-de-gestion-de-django.md) | Tareas programadas con cron y comandos de gestión de Django | Aceptada (17/12/2026) |
| [ADR-12](ADR-12-contenedores-con-docker-compose-identicos-en-local-y-en-prod.md) | Contenedores con Docker Compose idénticos en local y en producción | Aceptada (17/12/2026) |
| [ADR-13](ADR-13-hospedaje-en-un-servidor-virtual-vps-de-bajo-costo.md) | Hospedaje en un servidor virtual (VPS) de bajo costo | Aceptada en lo técnico (17/12/2026); proveedor y plan pendientes del despliegue |
| [ADR-14](ADR-14-respaldo-diario-con-pg-dump-copia-cifrada-fuera-del-servidor.md) | Respaldo diario con pg_dump, copia cifrada fuera del servidor y prueba de restauración | Aceptada (17/12/2026); destino de la copia externa pendiente del despliegue |
| [ADR-15](ADR-15-correo-de-recuperacion-de-contrasena-por-smtp-de-un-servicio.md) | Correo de recuperación de contraseña por SMTP de un servicio transaccional | Rechazada (17/12/2026) |
| [ADR-16](ADR-16-fotos-comprimidas-en-el-navegador-y-guardadas-en-un-volumen.md) | Fotos comprimidas en el navegador y guardadas en un volumen del servidor | Aceptada |
| [ADR-17](ADR-17-calidad-y-documentacion-openapi-con-drf-spectacular-y-ci-con.md) | Calidad y documentación: OpenAPI con drf-spectacular y CI con GitHub Actions | Aceptada (17/12/2026) |
| [ADR-18](ADR-18-usuarios-propios-del-sistema-sin-correo.md) | Usuarios propios del sistema, sin correo | Aceptada (17/12/2026) |
| [ADR-19](ADR-19-servicios-por-tema-en-funciones-y-carpeta-common.md) | Servicios por tema en funciones, carpeta `reglas/` y carpeta `common/` | Aceptada (19/12/2026); ajustada por ADR-20 (backend) y ADR-21 (frontend) |
| [ADR-20](ADR-20-backend-al-estilo-de-la-tesis-minera.md) | Backend al estilo del sistema de la tesis minera | Aceptada (19/12/2026) |
| [ADR-21](ADR-21-frontend-al-estilo-de-la-tesis-minera.md) | Frontend al estilo del sistema de la tesis minera | Aceptada (21/12/2026) |
| [ADR-22](ADR-22-listas-del-pedido-sin-conexion.md) | Las listas del pedido se guardan para trabajar sin conexión | Aceptada (21/12/2026) |
