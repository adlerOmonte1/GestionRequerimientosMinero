# Entorno de desarrollo

Fuente: D06 §6, §10 e HT01 (D04 §8). Los comandos paso a paso están en [guia-entorno-desarrollo.md](guia-entorno-desarrollo.md). Este archivo dice qué tiene que existir; los archivos ejecutables (`docker-compose.yml`, `Dockerfile`, settings) se crean en la HT01 siguiendo esto.

## Objetivo de la HT01

- Clonar el repositorio en un equipo nuevo y levantar el sistema en local siguiendo el README, sin pasos no documentados (HT01 CA1).
- Cada envío ejecuta pruebas y revisión de estilo en GitHub Actions y el resultado se ve (HT01 CA2).
- Sin contraseñas ni claves en el repositorio; todo se lee de variables de entorno (HT01 CA3).

## Servicios de Docker Compose (local y producción iguales, ADR-12)

| Servicio | Imagen o base | Qué hace | Fuente |
|---|---|---|---|
| `db` | PostgreSQL 16 | Base con el esquema `pedidos` y, en local, las tablas simuladas de la tesis (script 01). Sin puerto público en producción. | D06 §6, §13 |
| `api` | Python + Django 5.2 + Gunicorn | API REST bajo `/api`. | D06 §6 |
| `web` | Local: Node 20 con `ng serve` y proxy a `api:8000`. Preproducción y producción: Nginx | Local: servidor de desarrollo de Angular. Nginx: HTTPS, archivos de la SPA, `/api` hacia `api`, CSP. | D06 §6, §13 |
| `cron` | La misma imagen de `api` | Comandos: `alertas_por_plazo` y `reintentar_push` cada 5 min, `respaldar_bd` a las 02:00 de Lima, `reactivar_postergados` a las 00:05 (propuesta D08 §11). | D06 §6, ADR-11 |
| volumen `media` | — | Fotos de ítems, recepciones y fallas; servidas solo a usuarios autenticados. | D06 ADR-16 |

En desarrollo, el servicio `web` corre `ng serve` (Angular 17, Node 20) con un proxy de `/api` hacia el servicio `api`. La base se publica en el puerto 5433 del equipo; entre contenedores es `db:5432`.

## Variables de entorno

Nombres propuestos; los valores reales van en `.env`, que no se sube. Ver [`.env.example`](../../../.env.example).

| Variable | Uso | Fuente |
|---|---|---|
| `DJANGO_SECRET_KEY` | Secreto de Django | D06 §10.4 |
| `DJANGO_SETTINGS_MODULE`, `DJANGO_DEBUG`, `DJANGO_ALLOWED_HOSTS` | Entorno | D06 §7.3 |
| `DB_HOST`, `DB_PORT`, `DB_NAME`, `DB_USER`, `DB_PASSWORD` | Conexión como `pedidos_app` | D07 script 00 |
| `DB_MIGRATION_USER`, `DB_MIGRATION_PASSWORD` | `pedidos_propietario` para migraciones | D07 script 00 |
| `VAPID_PUBLIC_KEY`, `VAPID_PRIVATE_KEY`, `VAPID_SUBJECT` | Web Push | D06 §12.1 |
| `EMAIL_HOST`, `EMAIL_PORT`, `EMAIL_HOST_USER`, `EMAIL_HOST_PASSWORD`, `DEFAULT_FROM_EMAIL` | Recuperación de contraseña | D06 ADR-15 |
| `TZ=America/Lima` | Zona horaria | D06 §7.4 |

## Base de datos en local

1. Crear la base y los roles con `docs/arquitectura/base-de-datos/scripts-sql/00_esquema_y_roles.sql` (las claves se pasan como variables de psql).
2. Solo en desarrollo, `01_tablas_publicas_desarrollo.sql` simula `public.usuario` y `public.rol`. En producción esas tablas son las de la tesis (pendiente D07 §15 punto 1).
3. Las tablas del esquema `pedidos` se crean con las migraciones de Django y deben quedar iguales a `02_tablas.sql` a `05_permisos.sql`; `06_datos_iniciales.sql` tiene los catálogos iniciales (D03 §9.8) y `07_pruebas.sql` las pruebas P01 a P23.
4. `instalar.sh` arma una base de prueba desde cero con los scripts, útil para comparar contra las migraciones.

## Servidor (producción)

Ver [despliegue.md](despliegue.md). Proveedor, dominio, correo y destino de respaldos están pendientes (D06 §17).
