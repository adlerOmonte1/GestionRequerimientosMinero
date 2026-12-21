---
name: preparar-entorno
description: Guía la historia técnica HT01 (D04 §8): generar el backend Django y el frontend Angular con sus propias herramientas (django-admin, manage.py, Angular CLI) dentro de backend/ y frontend/, llevarlos a la estructura documentada, configurar variables de entorno, Docker Compose (db, api, web, cron), la base local con los scripts del D07 y la integración continua. Úsala cuando el usuario diga «prepara el entorno», «crea el proyecto Django», «genera el Angular», «HT01», «docker compose», «variables de entorno», «CI», «no me levanta el proyecto» o al clonar el repositorio en un equipo nuevo.
---

# Preparar el entorno (HT01)

| Fase | Entradas | Salida |
|---|---|---|
| Sprint 0, antes del primer caso de uso | Repositorio con `docs/` y `backend/`, `frontend/` vacíos | Sistema que corre en local siguiendo el README, CI en verde |

## Meta

Cumplir los tres criterios de la HT01: **CA1** clonar y ejecutar en un equipo nuevo sin pasos no documentados; **CA2** pruebas y estilo automáticos en cada envío; **CA3** ningún secreto en el repositorio, todo por variables de entorno (RNF16, RNF19, RNF20).

## Cuándo usarla

- Al crear por primera vez el backend o el frontend.
- Al cambiar Docker Compose, variables de entorno o el CI.
- Cuando el entorno no levanta en un equipo nuevo.

## Fuentes de verdad

| Qué | Dónde |
|---|---|
| **Guía paso a paso con todos los comandos** | `docs/arquitectura/infraestructura/guia-entorno-desarrollo.md` |
| Criterios de la HT01 | `docs/plan-de-trabajo/historias-tecnicas.md` |
| Servicios, variables y base local | `docs/arquitectura/infraestructura/entorno-desarrollo.md` |
| Tecnologías y versiones | `docs/arquitectura/estructura/tecnologias.md` |
| Estructura objetivo del backend y frontend | `docs/arquitectura/estructura/estructura-monorepo.md` |
| Despliegue y CI/CD | `docs/arquitectura/infraestructura/despliegue.md` |
| Decisiones B1–B7 y deuda técnica | `docs/pendientes.md` |
| Scripts SQL | `docs/arquitectura/base-de-datos/scripts-sql/` |
| Variables de ejemplo | `.env.example` |

## Decisiones ya tomadas

Resueltas el 16/12/2026 (`docs/pendientes.md`): las mismas versiones y herramientas de la tesis LogisticaMinera, porque ambos sistemas se unirán.

| Punto | Decisión |
|---|---|
| B1 | Python 3.12, Django 5.2 LTS; Node 20, Angular 17.3 |
| B2 | Angular Material 17.3 + CDK (`docs/arquitectura/diseno/interfaces-frontend.md`) |
| B3 | Backend: pytest-django, pytest-cov, factory-boy, ruff. Frontend: Karma + Jasmine, ESLint, Prettier |
| B4 | openpyxl 3.1 |
| B7 | django-environ, django-filter, Pillow, psycopg, idb |

Deuda técnica: Angular 17 y Node 20 sin soporte oficial (DT-01). Una versión distinta se registra con `actualizar-docs` antes de instalarla.

## Procedimiento

### 1. Backend, generado por Django

Comandos completos en la guía, §5. En resumen:

Todo corre **en Docker** con las versiones fijadas en las imágenes (Python 3.12 y Node 20): no se instala ni se reinstala nada en el equipo, tenga la versión de Python o de Node que tenga (verificado el 17/12/2026).

```bash
docker compose build api web
docker compose run --rm --no-deps api django-admin startproject config .   # solo si aún no existe
docker compose up -d db && make migrate && docker compose up -d
```

Requirements por entorno (D06 §10.1): `base.txt` (común), `dev.txt` (base + pruebas y estilo), `preprod.txt` (igual a producción) y `prod.txt` (base + Gunicorn).

Los paquetes son los de `tecnologias.md` más `psycopg`, el controlador de PostgreSQL que exige ADR-04. La versión de Python es la decidida en B1.

Después, a mano y solo lo documentado (`estructura-monorepo.md`):

1. `config/settings/` partido por entorno: `base.py`, `development.py`, `preproduction.py`, `production.py` y `test.py`, que leen todo de variables de entorno (mismo esquema que la tesis).
2. Base: `search_path=pedidos,public`, usuario `pedidos_app`; las migraciones con `pedidos_propietario` (`entorno-desarrollo.md`).
3. `TIME_ZONE = "America/Lima"` y `USE_TZ = True` (CG7, D06 §7.4); idioma español para los mensajes (propuesta de esta base: `LANGUAGE_CODE = "es-pe"`).
4. DRF: paginación de 20, `ManejadorErrores` como manejador de excepciones, sesión + CSRF (ADR-09).
5. `common/` con los módulos planos transversales (igual que `common/` de la tesis; equivalencias en la guía, §3, y ADR-19). Las apps se crean una por una con la skill `crear-app-django` cuando su sprint las necesite, no todas de golpe.
6. Dependencias fijadas en un archivo de requisitos con versiones exactas.

### 2. Frontend, generado por Angular CLI

Comandos completos y verificados en la guía, §8. Siempre dentro del contenedor `web` (Node 20), con `docker compose run --rm -T --no-deps web <comando>`:

```bash
npx @angular/cli@17.3.17 new frontend ...                       # en carpeta temporal, ver guía §8.1
npm install
npx ng add @angular/material@17.3.10 --skip-confirmation --theme=custom --typography --animations=enabled
npx ng add @angular/pwa@17.3.17 --skip-confirmation
npm install idb@8.0.3
npx ng add @angular-eslint/schematics@17.5.3 --skip-confirmation
npm install --save-dev prettier@3.3.3
```

En zsh escribe cada `ng generate` completo; no uses un bucle con una variable.

Después: carpetas `core/`, `shared/`, `offline/`, `notificaciones-push/`, `features/` (D06 §8, `estructura-monorepo.md`), proxy hacia `http://api:8000` (el servicio de Docker, no `localhost`) y entornos sin secretos.

### 3. Variables de entorno

1. Completa `.env.example` con **todas** las variables de `entorno-desarrollo.md`, sin valores reales.
2. `.env` nunca se sube (ya está en `.gitignore`).
3. Claves VAPID: una por entorno (D06 §12.1).

### 4. Docker Compose

Servicios `db`, `api`, `web`, `cron` y volumen `media`, iguales en local y producción (ADR-12). En desarrollo corren `db`, `api` y `web` (Angular con `ng serve`, guía §6); `cron` entra en el Sprint 2 y Nginx, que sirve la SPA con HTTPS, en la HT03. La base se publica en el puerto 5433 del equipo para no chocar con un PostgreSQL local. El Dockerfile vive en `backend/` (argumento `REQUIREMENTS`), el script de inicio de la base en `infra/postgres/initdb/` y Nginx en `infra/nginx/`. Comandos de cron del D06 y del D08 §11: `alertas_por_plazo`, `reintentar_push`, `respaldar_bd`, `reactivar_postergados`.

### 5. Base local

1. `00_esquema_y_roles.sql` (esquema, roles y extensiones), automático al crear el contenedor `db`.
2. Las tablas del esquema `pedidos` salen de las migraciones (skill `modelos-desde-er`), aplicadas con `pedidos_propietario`; después de cada `migrate` se reaplica `05_permisos.sql` (`make migrate` hace ambas cosas).
3. `instalar.sh` arma una base de referencia para comparar.

### 6. Integración continua

`.github/workflows/`: `backend.yml` (estilo y pytest), `frontend.yml` (estilo, pruebas y build) y `docs.yml` (`python3 scripts/docs/validar_docs.py`). Los secretos van en los secretos de GitHub (D06 §13).

### 7. README

Actualiza «Levantar el entorno» del `README.md` raíz con los comandos exactos. La prueba de CA1: otra persona (o un clon limpio) lo levanta solo con el README.

## Reglas

- **Nada hecho a mano que la herramienta genere.** Primero `startproject`, `startapp`, `ng new`, `ng generate`; luego se ajusta.
- Ninguna biblioteca fuera de `tecnologias.md`. Celery, Redis, JWT y WebSocket están descartados.
- Ningún secreto en archivos versionados, ni siquiera de prueba.
- Las versiones instaladas se anotan en `tecnologias.md` el mismo día.

## Lista de verificación

- [ ] Versiones de la guía instaladas (Python 3.12, Django 5.2, Node 20, Angular 17.3); `pywebpush` fijado.
- [ ] `backend/` generado con `django-admin` y ajustado a la estructura.
- [ ] `frontend/` generado con Angular CLI, con PWA.
- [ ] `.env.example` completo; sin secretos versionados (CA3).
- [ ] `docker compose up` levanta db, api, web y cron.
- [ ] Workflows de CI en verde (CA2).
- [ ] README probado en un clon limpio (CA1).

## Skills relacionadas

- Siguiente: `modelos-desde-er` (HT02), `crear-app-django`.
- Para registrar un cambio de versión: `actualizar-docs`.
- Para el issue y la rama de la HT01: `flujo-git-y-sprints` (nombres en `docs/arquitectura/estructura/convenciones.md`).
