# Tecnologías y versiones

Todo sale del D06 (contenedores §6, ADR §14) y del D08. Donde el expediente no fija una versión se usa la de la tesis LogisticaMinera, porque ambos sistemas se unirán (decisión B1 del 16/12/2026, [pendientes](../../pendientes.md)). Las versiones exactas de cada biblioteca están en `backend/requirements/*.txt` y `frontend/package.json` una vez creados; la [guía del entorno](../infraestructura/guia-entorno-desarrollo.md) tiene las de partida. No uses otra tecnología sin registrar antes un ADR.

## Backend

| Pieza | Tecnología | Versión | Fuente |
|---|---|---|---|
| Lenguaje | Python | 3.12 (la de la tesis) | B1 |
| Framework | Django | 5.2 LTS | D06 ADR-02 |
| API | Django REST Framework | 3.16 (la primera con soporte de Django 5.2; la tesis usa 3.15) | D06 ADR-02, B1 |
| Documentación de la API | drf-spectacular (OpenAPI 3) en `/api/docs/`, solo Administrador | — | D06 §7.4, ADR-17 |
| Servidor de aplicación | Gunicorn (2 procesos en el plan de 1 GiB) | — | D06 §6, RT10 |
| Web Push | pywebpush con claves VAPID | — | D06 ADR-06 |
| Contraseñas | Hash PBKDF2 de Django (o Argon2) | — | D06 §13 |
| Pruebas | pytest-django | — | D06 §10.4 |
| Tareas programadas | cron + comandos de gestión de Django | — | D06 ADR-11 |
| Exportar a Excel (RF53) | openpyxl | 3.1 | B4 |
| Variables de entorno | django-environ | 0.11 | B7 |
| Filtros de la API | django-filter | 25 (la primera con soporte de Django 5.2; la tesis usa 24) | B7 |
| Imágenes | Pillow (verificación de fotos en el servidor) | 12 | B7, ADR-16 |
| Controlador de PostgreSQL | psycopg[binary] | 3.2.10 | ADR-04 |
| Cobertura y datos de prueba | pytest-cov, factory-boy | 5, 3.3 | B3 |
| Estilo | ruff (formato y lint) | 0.4 | B3 |

## Base de datos

| Pieza | Tecnología | Fuente |
|---|---|---|
| Motor | PostgreSQL 16, esquema propio `pedidos`, `search_path=pedidos,public` | D06 ADR-04, D07 |
| Extensiones | `unaccent` y `pg_trgm` (búsqueda sin tildes y por similitud, RF07 y RF46) | D07 script 00 |
| Usuarios | Tablas propias `pedidos.usuario` y `pedidos.rol`, con los campos del sistema de ingresos de mineral; modelo de usuario de Django en la app `cuentas` | ADR-18, RNF17 |
| Roles | `pedidos_propietario` (migraciones) y `pedidos_app` (API, sin UPDATE ni DELETE en la auditoría) | D07 script 00 y 05 |

## Frontend

| Pieza | Tecnología | Versión | Fuente |
|---|---|---|---|
| Framework | Angular, SPA instalable (PWA), funcionalidades con carga diferida | 17.3 (la de la tesis; ver DT-01) | D06 ADR-03, B1 |
| Entorno | Node.js | 20 | B1 |
| Lenguaje | TypeScript | 5.4 | D06 §6 |
| Sin conexión | Angular Service Worker más un script propio (Background Sync y push), IndexedDB con `idb` para borradores | idb 8 | D06 §8.4, ADR-05, B7 |
| Fotos | Compresión en el navegador hasta 1 MB (JPEG, PNG o WebP) | — | D06 ADR-16 |
| Biblioteca de componentes | Angular Material y CDK con tema propio del D05 §6 ([interfaces-frontend.md](../diseno/interfaces-frontend.md)) | 17.3 | B2 |
| Pruebas | Karma y Jasmine, con cobertura | Karma 6.4, Jasmine 5.1 | D06 §10.4, B3 |
| Estilo | ESLint con angular-eslint, y Prettier | angular-eslint 17.5, ESLint 8.57, Prettier 3.3 | B3 |

## Infraestructura y operación

| Pieza | Tecnología | Fuente |
|---|---|---|
| Contenedores | Docker Compose, igual en local y en producción, `restart: unless-stopped` | D06 ADR-12, §10.6 |
| Servidor web | Nginx: HTTPS (Let's Encrypt, HSTS), sirve la SPA, reenvía `/api` a Gunicorn, CSP | D06 §6, §13 |
| Servidor | VPS Linux Ubuntu 24.04 LTS, 1 a 2 vCPU, 2 GB, 25 GB SSD, swap 2 GB. Proveedor pendiente: único punto abierto, se decide en el despliegue (HT03) | D06 §10.2, ADR-13 |
| CI/CD | GitHub Actions: pruebas y estilo en cada envío; despliegue por SSH al etiquetar v0.1.0 a v1.0.0 | D06 §10.4, ADR-17 |
| Respaldos | `pg_dump` diario a las 02:00 de Lima, 7 días locales, copia cifrada externa (30 diarias, 12 mensuales) | D06 §10.5, ADR-14 |
| Correo | No se usa: el Administrador restablece las contraseñas | ADR-18 (ADR-15 rechazada) |
| Monitoreo | Servicio externo gratuito que consulta `/api/salud/` cada 5 minutos | D06 §10.6 |

## Lo que no se usa

- WebSocket (las pantallas abiertas consultan la bandeja cada 60 segundos, D06 §12.1).
- JWT (se usa la sesión de Django en cookie, ADR-09).
- Celery y Redis (alternativa descartada de ADR-11).
- Copias locales de datos del servidor en el celular: IndexedDB guarda solo borradores (D06 §8.4). Única excepción: el service worker conserva las listas de unidades, frentes y categorías, y la app recuerda quién entró por última vez (ADR-22).
