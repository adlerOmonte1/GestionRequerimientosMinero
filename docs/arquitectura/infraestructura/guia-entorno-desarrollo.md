# Guía para crear el entorno de desarrollo (HT01)

Paso a paso, con todos los comandos, para pasar de `backend/` y `frontend/` vacíos a un sistema que corre en local con Docker. Cumple los criterios de la HT01 (`docs/plan-de-trabajo/historias-tecnicas.md`): **CA1** se levanta siguiendo instrucciones, **CA2** pruebas y estilo automáticos, **CA3** sin secretos en el repositorio.

Todos los comandos se ejecutan desde la raíz del monorepo (`monorepo-base/`) salvo que el paso diga otra cosa. Están pensados para macOS con zsh; en Linux cambia solo la instalación de las herramientas (paso 1).

> **Versiones.** Las decisiones están tomadas (16/12/2026, `docs/pendientes.md`): las mismas versiones y herramientas que la tesis LogisticaMinera, porque ambos sistemas se unirán. Los servicios corren **en Docker con esas versiones exactas** (Python 3.12 en el contenedor de la API, Node 20 en el del frontend), así que **no importa qué Python o Node tengas instalados en el equipo y no hace falta reinstalarlos**. La única diferencia con la tesis es Django 5.2 LTS (ADR-02). Angular 17 y Node 20 están fuera de soporte oficial: deuda técnica DT-01.
>
> **Estado:** esta guía se ejecutó y verificó el 17/12/2026. Los comandos y archivos de abajo son los que funcionaron.

## Contenido

1. [Herramientas del equipo](#1-herramientas-del-equipo)
2. [Decisiones que se confirman antes](#2-decisiones-que-se-confirman-antes)
3. [Cómo queda el repositorio](#3-cómo-queda-el-repositorio)
4. [Variables de entorno](#4-variables-de-entorno)
5. [Backend Django](#5-backend-django)
6. [Docker y Docker Compose](#6-docker-y-docker-compose)
7. [Base de datos](#7-base-de-datos)
8. [Frontend Angular](#8-frontend-angular)
9. [Calidad: estilo y pruebas](#9-calidad-estilo-y-pruebas)
10. [Integración continua](#10-integración-continua)
11. [Git: primer commit](#11-git-primer-commit)
12. [Uso diario](#12-uso-diario)
13. [Verificación de la HT01](#13-verificación-de-la-ht01)
14. [Problemas frecuentes](#14-problemas-frecuentes)

---

## 1. Herramientas del equipo

Solo se necesitan dos cosas instaladas en el equipo:

| Herramienta | Para qué | Versión |
|---|---|---|
| Docker Desktop | Corre la base, la API y el frontend con las versiones correctas | La vigente, con Docker Compose v2 |
| Git | Control de versiones | La vigente |

Opcionales: GitHub CLI (`gh`) para issues y PR, y un Python local **solo** para el autocompletado del editor y para `scripts/docs/validar_docs.py` (cualquier Python 3 sirve; el validador no usa bibliotecas externas).

**No hace falta** tener Python 3.12 ni Node 20 en el equipo. Si tienes otras versiones (por ejemplo Python 3.14 y Node 24), se quedan como están: las dependencias del proyecto se instalan y se ejecutan dentro de los contenedores. Las versiones reales se comprueban así:

```bash
docker compose exec api python --version                     # 3.12.x
docker compose run --rm --no-deps web node --version         # v20.x
docker compose run --rm --no-deps web npx ng version         # Angular CLI 17.3.x
```

Antes de empezar, abre Docker Desktop y espera a que diga «Running». Comprueba:

```bash
docker --version && docker compose version && git --version
```

Puertos que usa el proyecto en tu equipo: **8000** (API), **4200** (frontend) y **5433** (PostgreSQL; el 5432 se deja libre por si tienes un PostgreSQL local). Para ver si alguno está ocupado: `nc -zv 127.0.0.1 8000`.

## 2. Decisiones tomadas

| Punto | Decisión | Fuente |
|---|---|---|
| B1 Backend | Python 3.12, Django 5.2 LTS | Tesis, ADR-02 |
| B1 Frontend | Node.js 20, Angular 17.3, TypeScript 5.4 | Tesis (`frontend/package.json`, `.nvmrc`) |
| B2 Componentes | Angular Material 17.3 + CDK, con el tema de `docs/arquitectura/diseno/interfaces-frontend.md` | Tesis, D05 §6 y §10 |
| B3 Backend | pytest-django, pytest-cov, factory-boy, ruff | Tesis |
| B3 Frontend | Karma + Jasmine con cobertura, ESLint (angular-eslint), Prettier | Tesis |
| B4 Excel | openpyxl 3.1 | Tesis |
| B7 Apoyo | django-environ, django-filter, Pillow, psycopg; en el frontend, idb para IndexedDB | Tesis |
| Estilos | SCSS | Tesis |

Versiones del backend frente a la tesis:

| Biblioteca | Tesis | Este sistema | Por qué cambia |
|---|---|---|---|
| Django | 5.0 | **5.2** | ADR-02 fija 5.2 LTS (DT-02: la tesis sube al unir) |
| djangorestframework | 3.15 | **3.16** | 3.16 es la primera con soporte declarado de Django 5.2 |
| django-filter | 24 | **25** | 25 es la primera con soporte declarado de Django 5.2 |
| drf-spectacular | 0.27 | **0.28** | Acompaña a DRF 3.16 |
| psycopg[binary], django-environ, Pillow, openpyxl, gunicorn, pytest, pytest-django, pytest-cov, factory-boy, ruff | — | Iguales a la tesis | — |
| pywebpush | — | La vigente al instalar, luego fijada | La tesis no tiene Web Push (ADR-06) |

No se usan: Celery, Redis, JWT (la tesis usa SimpleJWT; aquí la sesión de Django, ADR-09), WebSocket, django-cors-headers (el frontend llega por proxy y luego por Nginx en el mismo dominio).

## 3. Cómo queda el repositorio

Así queda al terminar esta guía. Es la estructura de `docs/arquitectura/estructura/estructura-monorepo.md`, con la forma de trabajo de la tesis (settings por entorno, requirements por entorno, utilidades transversales).

```text
monorepo-base/
├── .env                      # local, NO se sube
├── .env.example              # plantilla, sí se sube
├── docker-compose.yml        # desarrollo: db + api
├── Makefile
├── infra/
│   └── postgres/initdb/00_esquema_y_roles.sh   # crea el esquema pedidos y sus roles
├── backend/
│   ├── Dockerfile
│   ├── .dockerignore
│   ├── manage.py
│   ├── pyproject.toml        # ruff y pytest
│   ├── requirements/
│   │   ├── base.txt          # lo común a todos los entornos
│   │   ├── dev.txt           # base + herramientas de desarrollo y pruebas
│   │   ├── preprod.txt       # igual a producción: lo que se prueba es lo que se publica
│   │   └── prod.txt          # base + Gunicorn
│   ├── config/
│   │   ├── settings/
│   │   │   ├── base.py
│   │   │   ├── development.py
│   │   │   ├── preproduction.py   # «Pruebas en la nube» del D06 §10.1
│   │   │   ├── production.py
│   │   │   └── test.py            # pytest y CI
│   │   ├── urls.py  wsgi.py  asgi.py
│   ├── common/               # transversal, módulos planos como en la tesis (ADR-19)
│   │   ├── excepciones.py  manejador_errores.py  eventos.py  reloj.py
│   │   ├── red.py  permisos.py
│   └── apps/                 # se crean una a una con la skill crear-app-django
└── frontend/
    ├── proxy.conf.json
    └── src/app/
        ├── core/{autorizacion,errores,guards,http,layout,sesion…}/   # como la tesis (ADR-21)
        ├── models/  shared/  testing/  offline/  notificaciones-push/
        └── features/{auth,catalogos,pedidos,atencion,despachos,mantenimiento,reportes-bandeja}/
```

Equivalencias con la tesis LogisticaMinera, para orientarse:

| Tesis | Aquí | Contenido |
|---|---|---|
| `common/correlativo.py` | `common/correlativo.py` (cuando un módulo lo necesite) | `GeneradorCodigo` (PED, DES, MAN) |
| `common/eventos.py` | `common/eventos.py` | `EventoDominio`, `PublicadorEventos` |
| `common/excepciones.py` y `utils/manejador_errores.py` | `common/excepciones.py` y `common/manejador_errores.py` | `ErrorNegocio`, sus 4 subclases y el manejador |
| `common/reloj.py` | `common/reloj.py` | `Reloj`, `HoraLima` |
| `common/red.py` | `common/red.py` | `direccion_ip` |
| — | `common/permisos.py` y, cuando se necesite, `common/estados.py` | `PermisoPorPerfil`, `MaquinaEstados` |
| `config/settings/*` | igual | Un archivo por entorno |
| `requirements/base, dev, prod` | más `preprod` | Un archivo por entorno |

## 4. Variables de entorno

```bash
cp .env.example .env
```

Abre `.env` y completa los valores. Para desarrollo:

```bash
# Genera una clave de Django y pégala en DJANGO_SECRET_KEY
python3 -c "import secrets; print(secrets.token_urlsafe(50))"
```

| Variable | Desarrollo con Docker | Nota |
|---|---|---|
| `DJANGO_SETTINGS_MODULE` | `config.settings.development` | |
| `DJANGO_SECRET_KEY` | la generada | Distinta en cada entorno |
| `DB_HOST` | `db` | `localhost` si corres Django fuera de Docker |
| `DB_NAME` | `consmin_pedidos_dev` | |
| `POSTGRES_USER`, `POSTGRES_PASSWORD` | `postgres`, una clave local | Solo el contenedor local los usa |
| `DB_PASSWORD`, `DB_MIGRATION_PASSWORD` | claves locales | Roles `pedidos_app` y `pedidos_propietario` |
| `VAPID_*` | las que genera `docker compose exec api python manage.py generar_claves_vapid` | Web Push (M07). Un par distinto en cada entorno; vacías, la bandeja funciona pero no llegan avisos al teléfono. Tras ponerlas, `docker compose up -d` |

`.env` ya está en `.gitignore`. Nunca lo subas (HT01 CA3).

## 5. Backend Django

### 5.1 Entorno virtual (opcional)

La API **no** necesita un entorno virtual en el equipo: corre en Docker. Créalo solo si quieres autocompletado en el editor, y no instales con él las dependencias de la API si tu Python es muy nuevo (algunas bibliotecas aún no tienen versión para él):

```bash
cd backend
python3 -m venv .venv          # el .venv está en .gitignore y en .dockerignore
```

Para que el editor reconozca Django, usa el intérprete del contenedor (Dev Containers) o instala allí `requirements/dev.txt` con Python 3.12.

### 5.2 Archivos de requirements

Cuatro archivos, uno por entorno (D06 §10.1). Versiones de la tesis, con los ajustes de la sección 2.

```bash
mkdir -p requirements

cat > requirements/base.txt <<'EOF'
# Común a todos los entornos. Fuente: docs/arquitectura/estructura/tecnologias.md
Django==5.2.*                    # ADR-02: 5.2 LTS
djangorestframework==3.16.*      # ADR-02
drf-spectacular==0.28.*          # ADR-17: OpenAPI en /api/docs/
django-filter==25.*              # filters.py de cada app
django-environ==0.11.*           # lee .env y variables de entorno
psycopg[binary]==3.2.10          # ADR-04: controlador de PostgreSQL 16
Pillow==12.*                     # verificación de fotos en el servidor (ADR-16)
openpyxl==3.1.*                  # RF53: exportar a Excel
pywebpush                        # ADR-06: Web Push con VAPID (se fija tras instalar)
EOF

cat > requirements/dev.txt <<'EOF'
# Desarrollo local y CI
-r base.txt
pytest==8.*
pytest-django==4.8.*             # D06 §10.4
pytest-cov==5.*                  # cobertura
factory-boy==3.3.*               # datos de prueba
ruff==0.4.*                      # formato y lint
EOF

cat > requirements/prod.txt <<'EOF'
# Producción
-r base.txt
gunicorn==22.0.*                 # D06 §6: servidor de aplicación
EOF

cat > requirements/preprod.txt <<'EOF'
# Pruebas en la nube (D06 §10.1): idéntico a producción a propósito,
# para que lo que se prueba sea exactamente lo que se publica.
-r prod.txt
EOF

pip install -r requirements/dev.txt
```

**Fijar pywebpush.** Es la única sin versión de la tesis:

```bash
pip freeze | grep -i pywebpush
```

Reemplaza `pywebpush` en `base.txt` por la línea que muestre (`pywebpush==x.y.z`).

**Si pip reporta un conflicto** entre versiones (por ejemplo, porque una versión menor de la tesis no admite Django 5.2), sube solo esa biblioteca a la menor versión que pip acepte, anótala en la sección 2 de esta guía y en `tecnologias.md`, y haz un commit `build(deps): …`. Para actualizar una biblioteca más adelante: se cambia la versión en el `.txt`, se instala, se corren las pruebas y se hace el commit.

Gunicorn no se instala en local: `pip install -r requirements/prod.txt` solo si necesitas probarlo.

### 5.3 Generar el proyecto con Django

Se genera con la herramienta de Django, dentro de Docker para usar Python 3.12. Primero hay que construir la imagen (paso 6.1) con los requirements del paso 5.2:

```bash
cd backend
docker compose -f ../docker-compose.yml build api       # solo la primera vez
docker compose -f ../docker-compose.yml run --rm --no-deps api django-admin startproject config .
cd ..
```

Si ya lo generaste de otra forma, no lo repitas: pasa al 5.4.

### 5.4 Settings por entorno

Django genera un solo `config/settings.py`. Conviértelo en un paquete `config/settings/` con un archivo por entorno:

```bash
cd backend/config
mkdir settings && mv settings.py settings/base.py && touch settings/__init__.py
cd ../..
```

> **Error frecuente.** `base.py` se **reemplaza completo** con el contenido de abajo. No lo mezcles con el archivo que generó Django ni pegues el contenido debajo: quedan dos `SECRET_KEY`, y faltan `INSTALLED_APPS` y `DATABASES`.

`backend/config/settings/base.py`:

```python
"""Configuración común a todos los entornos (D06 §7.3).

Cada entorno (development, preproduction, production, test) importa esto y ajusta lo suyo.
Todo valor que cambia entre entornos o es secreto se lee de variables de entorno (HT01 CA3, RNF16).
"""

from pathlib import Path

import environ

# backend/config/settings/base.py -> parents[2] es backend/, parents[3] es la raíz del monorepo
BASE_DIR = Path(__file__).resolve().parents[2]
RAIZ_MONOREPO = BASE_DIR.parent

env = environ.Env()
# En local fuera de Docker se lee el .env de la raíz; en Docker las variables ya vienen del entorno.
if (RAIZ_MONOREPO / ".env").exists():
    environ.Env.read_env(RAIZ_MONOREPO / ".env")

SECRET_KEY = env("DJANGO_SECRET_KEY")
DEBUG = env.bool("DJANGO_DEBUG", default=False)
ALLOWED_HOSTS = env.list("DJANGO_ALLOWED_HOSTS", default=[])

INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    # Terceros
    "rest_framework",
    "django_filters",
    "drf_spectacular",
    # Proyecto (las demás apps se agregan con la skill crear-app-django cuando toque su sprint)
    "common",
    "apps.cuentas",
]

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]

ROOT_URLCONF = "config.urls"
WSGI_APPLICATION = "config.wsgi.application"
ASGI_APPLICATION = "config.asgi.application"

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
            ],
        },
    },
]

# Base de datos: PostgreSQL 16, esquema propio «pedidos» (D06 §9, ADR-04)
DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.postgresql",
        "HOST": env("DB_HOST"),
        "PORT": env.int("DB_PORT", default=5432),
        "NAME": env("DB_NAME"),
        "USER": env("DB_USER"),
        "PASSWORD": env("DB_PASSWORD"),
        "OPTIONS": {"options": "-c search_path=pedidos,public"},
    }
}
DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

AUTH_PASSWORD_VALIDATORS = [
    {"NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator"},
    {"NAME": "django.contrib.auth.password_validation.MinimumLengthValidator"},
    {"NAME": "django.contrib.auth.password_validation.CommonPasswordValidator"},
    {"NAME": "django.contrib.auth.password_validation.NumericPasswordValidator"},
]

# Idioma y hora (D06 §7.4, CG7): se guarda en UTC y se muestra en hora de Lima
LANGUAGE_CODE = "es-pe"  # propuesta de esta base: mensajes en español
TIME_ZONE = "America/Lima"
USE_I18N = True
USE_TZ = True

STATIC_URL = "static/"
STATIC_ROOT = BASE_DIR / "staticfiles"
MEDIA_URL = "media/"
MEDIA_ROOT = BASE_DIR / "media"  # volumen media (ADR-16)

# API REST (D06 §7.4, ADR-09)
REST_FRAMEWORK = {
    "DEFAULT_AUTHENTICATION_CLASSES": ["rest_framework.authentication.SessionAuthentication"],
    "DEFAULT_PERMISSION_CLASSES": ["rest_framework.permissions.IsAuthenticated"],
    "DEFAULT_PAGINATION_CLASS": "rest_framework.pagination.PageNumberPagination",
    "PAGE_SIZE": 20,
    "DEFAULT_FILTER_BACKENDS": ["django_filters.rest_framework.DjangoFilterBackend"],
    "DEFAULT_SCHEMA_CLASS": "drf_spectacular.openapi.AutoSchema",
    # Se activa al crear ManejadorErrores:
    # "EXCEPTION_HANDLER": "common.manejador_errores.manejar_errores",
}

SPECTACULAR_SETTINGS = {
    "TITLE": "API · Pedidos y despachos mina–oficina",
    "VERSION": "0.1.0",
    "SERVE_INCLUDE_SCHEMA": False,
}

# Sesión y CSRF (D06 §13)
SESSION_COOKIE_HTTPONLY = True
SESSION_COOKIE_SAMESITE = "Lax"
CSRF_COOKIE_SAMESITE = "Lax"
```

Un archivo por entorno, cortos, que importan `base` y ajustan lo suyo:

```python
# development.py
"""Local con Docker Compose (D06 §10.1)."""

from .base import *  # noqa: F401,F403

DEBUG = True
```

```python
# test.py
"""pytest y CI. Usa PostgreSQL 16, igual que producción.

select_for_update y las funciones del D07 no existen en SQLite.
"""

from .base import *  # noqa: F401,F403

DEBUG = False
PASSWORD_HASHERS = ["django.contrib.auth.hashers.MD5PasswordHasher"]  # solo acelera las pruebas
```

```python
# production.py
"""Producción en el VPS (D06 §10, §13)."""

from .base import *  # noqa: F401,F403

DEBUG = False
SESSION_COOKIE_SECURE = True
CSRF_COOKIE_SECURE = True
SECURE_SSL_REDIRECT = True
SECURE_HSTS_SECONDS = 31536000
SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")
```

```python
# preproduction.py
"""Pruebas en la nube (D06 §10.1): misma configuración que producción, con sus propias variables."""

from .production import *  # noqa: F401,F403
```

En `manage.py`, `config/wsgi.py` y `config/asgi.py`, el valor por defecto de `DJANGO_SETTINGS_MODULE` debe ser `config.settings.development` (en el contenedor lo fija además el Compose).

Puntos que hay que respetar:

| Punto | Por qué |
|---|---|
| `SECRET_KEY`, base de datos y hosts salen de variables de entorno | HT01 CA3: sin secretos en el repositorio |
| `DB_USER` es `pedidos_app`, no `postgres` | La API trabaja con el rol de mínimos permisos (D07); las migraciones usan `pedidos_propietario` |
| `DJANGO_ALLOWED_HOSTS` incluye `api` | El proxy del frontend llama a la API con el nombre del servicio |
| `TIME_ZONE = "America/Lima"` y `USE_TZ = True` | Se guarda en UTC y se muestra en hora de Lima (CG7) |

### 5.5 Estructura transversal y apps

```bash
mkdir -p common apps
touch common/__init__.py apps/__init__.py
cat > common/apps.py <<'EOF'
from django.apps import AppConfig


class CommonConfig(AppConfig):
    name = "common"
    label = "core"  # conserva el historial de migraciones del paquete que se llamó core
    verbose_name = "Común"
EOF
```

Las piezas de `common/` (`MaquinaEstados`, `GeneradorCodigo`, `ErrorNegocio`…) se escriben con las skills `caso-de-uso-backend`, `maquina-estados` y `solid-buenas-practicas-backend`. Las apps se crean **cuando su sprint las necesite**, una por una:

```bash
mkdir -p apps/cuentas && python manage.py startapp cuentas apps/cuentas
```

y se ajustan con la skill `crear-app-django` (`name = "apps.cuentas"` en `apps.py`, carpetas por capa).

### 5.6 Rutas base y documentación de la API

En `config/urls.py`:

```python
from django.contrib import admin
from django.urls import include, path
from drf_spectacular.views import SpectacularAPIView, SpectacularSwaggerView

urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/v1/schema/", SpectacularAPIView.as_view(), name="schema"),
    path("api/docs/", SpectacularSwaggerView.as_view(url_name="schema"), name="docs"),  # solo Administrador al activar permisos (D06 §7.4)
    # path("api/v1/", include("apps.pedidos.urls")),  # una línea por app
]
```

### 5.7 Configuración de ruff y pytest

```bash
cat > pyproject.toml <<'EOF'
[tool.ruff]
line-length = 100
target-version = "py312"
extend-exclude = ["migrations", ".venv"]

[tool.ruff.lint]
select = ["E", "F", "W", "I", "N", "UP", "B", "DJ", "SIM"]   # pycodestyle, pyflakes, isort, nombres PEP 8, Django…

[tool.ruff.format]
quote-style = "double"

[tool.pytest.ini_options]
DJANGO_SETTINGS_MODULE = "config.settings.test"
python_files = ["test_*.py"]
addopts = "-ra --strict-markers"
EOF

cat > .dockerignore <<'EOF'
.venv
__pycache__
*.pyc
.pytest_cache
.ruff_cache
.coverage
htmlcov
media
staticfiles
EOF

deactivate
cd ..
```

## 6. Docker y Docker Compose

Tres servicios, con las versiones fijadas en sus imágenes: `db` (PostgreSQL 16), `api` (Python 3.12 y Django) y `web` (Node 20 y Angular 17).

### 6.1 Imágenes

`backend/Dockerfile`:

```dockerfile
# Imagen de la API (D06 §6, ADR-12). REQUIREMENTS elige el archivo: dev, preprod o prod.
FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    TZ=America/Lima

WORKDIR /app

# Cliente de PostgreSQL para comandos de base y respaldos (respaldar_bd, ADR-14)
RUN apt-get update \
    && apt-get install -y --no-install-recommends postgresql-client \
    && rm -rf /var/lib/apt/lists/*

ARG REQUIREMENTS=dev
COPY requirements/ requirements/
RUN pip install --no-cache-dir -r requirements/${REQUIREMENTS}.txt

COPY . .

EXPOSE 8000
CMD ["python", "manage.py", "runserver", "0.0.0.0:8000"]
```

`frontend/Dockerfile` (incluye Chromium para correr las pruebas de Karma sin ventana):

```dockerfile
# Imagen de desarrollo del frontend (D06 §8, ADR-03). Node 20 y Angular 17.3, como la tesis.
# Chromium permite correr las pruebas de Karma sin ventana (npm run test:ci) dentro del contenedor.
FROM node:20-slim

ENV NG_CLI_ANALYTICS=false \
    CHROME_BIN=/usr/bin/chromium \
    TZ=America/Lima

RUN apt-get update \
    && apt-get install -y --no-install-recommends chromium \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app
EXPOSE 4200
```

En preproducción y producción la imagen de la API se construye con `REQUIREMENTS=prod` y arranca con Gunicorn; ese archivo de Compose se escribe en la HT03.

### 6.2 Inicialización de la base local

El contenedor de PostgreSQL ejecuta los scripts de `/docker-entrypoint-initdb.d` **solo la primera vez** que crea su volumen. Este crea el esquema `pedidos`, sus roles y las extensiones con el script 00 del D07; las tablas las crean las migraciones de Django. `infra/postgres/initdb/00_esquema_y_roles.sh`:

```bash
#!/bin/bash
# Solo desarrollo. Crea el esquema pedidos, sus roles y las extensiones con el script 00 del D07.
# Las tablas las crean las migraciones de Django (make migrate).
set -euo pipefail
psql -v ON_ERROR_STOP=1 -U "$POSTGRES_USER" -d "$POSTGRES_DB" \
     -v clave_propietario="$DB_MIGRATION_PASSWORD" -v clave_app="$DB_PASSWORD" \
     -f /scripts-sql/00_esquema_y_roles.sql
```

```bash
chmod +x infra/postgres/initdb/00_esquema_y_roles.sh
```

### 6.3 Compose de desarrollo

`docker-compose.yml`:

```yaml
# Desarrollo local (D06 §10.1, ADR-12). Producción tiene su propio archivo (HT03).
# Versiones: Python 3.12 en backend/Dockerfile y Node 20 en frontend/Dockerfile, sin depender
# de lo que haya instalado en el equipo.
name: consmin-pedidos

services:
  db:
    image: postgres:16
    environment:
      POSTGRES_USER: ${POSTGRES_USER}
      POSTGRES_PASSWORD: ${POSTGRES_PASSWORD}
      POSTGRES_DB: ${DB_NAME}
      DB_PASSWORD: ${DB_PASSWORD}
      DB_MIGRATION_PASSWORD: ${DB_MIGRATION_PASSWORD}
      TZ: America/Lima
      PGTZ: America/Lima
    ports:
      - "5433:5432"            # 5433 en el equipo para no chocar con un PostgreSQL local en el 5432; entre contenedores sigue siendo db:5432
    volumes:
      - db:/var/lib/postgresql/data
      - ./infra/postgres/initdb:/docker-entrypoint-initdb.d:ro
      - ./docs/arquitectura/base-de-datos/scripts-sql:/scripts-sql:ro
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U ${POSTGRES_USER} -d ${DB_NAME}"]
      interval: 5s
      timeout: 5s
      retries: 10

  api:
    build:
      context: ./backend
      args:
        REQUIREMENTS: dev
    env_file: .env
    environment:
      DJANGO_SETTINGS_MODULE: config.settings.development
      DB_HOST: db
    ports:
      - "8000:8000"
    volumes:
      - ./backend:/app
      - media:/app/media
    depends_on:
      db:
        condition: service_healthy

  web:
    build:
      context: ./frontend
    # npm install es rápido cuando todo está al día; deja el contenedor listo tras cambiar package.json
    command: sh -c "npm install --no-audit --no-fund && npx ng serve --host 0.0.0.0 --port 4200 --poll 2000"
    ports:
      - "4200:4200"
    volumes:
      - ./frontend:/app
      - web_node_modules:/app/node_modules     # node_modules de Linux, separado del que haya en el equipo
    depends_on:
      - api

  # Tareas programadas (ADR-11): la imagen de api corriendo cron en vez del servidor. Las tareas y
  # sus horas están en infra/cron/. respaldar_bd se agrega con el despliegue (HT03).
  cron:
    build:
      context: ./backend
      args:
        REQUIREMENTS: dev
    command: sh /cron/iniciar.sh
    env_file: .env
    environment:
      DJANGO_SETTINGS_MODULE: config.settings.development
      DB_HOST: db
    volumes:
      - ./backend:/app
      - ./infra/cron:/cron:ro
    depends_on:
      db:
        condition: service_healthy

  # Nginx con HTTPS para preproducción y producción: se agrega en la HT03.

volumes:
  db:
  media:
  web_node_modules:
```

Detalles que importan:

- **`web_node_modules`** es un volumen aparte para `node_modules`. Así el frontend instala sus dependencias de Linux dentro del contenedor y no choca con un `node_modules` de macOS que pueda haber en la carpeta.
- **`ports: 5433:5432`**: en tu equipo la base es el 5433; entre contenedores sigue siendo `db:5432`, que es lo que usa `DB_PORT` del `.env`.
- El frontend llama a la API por el nombre `api` (`frontend/proxy.conf.json`), no por `localhost`.

### 6.4 Levantar

```bash
docker compose build api web           # la primera vez tarda unos minutos
docker compose up -d db
docker compose logs db | grep -E "CREATE ROLE|CREATE SCHEMA|ready to accept"
make migrate                           # paso 7
docker compose up -d                   # levanta también api y web
docker compose ps
```

Comprueba: <http://localhost:8000/api/docs/> (documentación de la API), <http://localhost:4200> (frontend) y <http://localhost:4200/api/docs/> (la misma API a través del proxy del frontend).

## 7. Base de datos

Las migraciones se aplican con el rol **propietario** del esquema (`pedidos_propietario`) y la API trabaja con `pedidos_app`. `make migrate` hace las dos cosas:

```bash
make migrate
```

Equivale a:

```bash
set -a; . ./.env; set +a
docker compose run --rm -e DB_USER=$DB_MIGRATION_USER -e DB_PASSWORD=$DB_MIGRATION_PASSWORD api python manage.py migrate
scripts/dev/aplicar_permisos.sh
```

Después de cada `migrate` hay que dar permisos a `pedidos_app` sobre las tablas nuevas, porque el script 05 del D07 otorga sobre las tablas que existen en ese momento. `scripts/dev/aplicar_permisos.sh`:

```bash
#!/bin/bash
# Aplica los permisos de pedidos_app sobre las tablas que ya existen (D07 script 05).
# El REVOKE del script 05 nombra las tablas de auditoría e historial: mientras no existan
# (antes de las apps auditoria, atencion, despachos y mantenimiento) solo se aplican los GRANT.
# Se corre después de cada migrate: make migrate lo hace solo.
set -euo pipefail
cd "$(dirname "$0")/../.."
set -a; source .env; set +a

psql_db() {
  docker compose exec -T -e PGPASSWORD="$DB_MIGRATION_PASSWORD" db \
    psql -v ON_ERROR_STOP=1 -q -h localhost -U "$DB_MIGRATION_USER" -d "$DB_NAME" "$@"
}

faltan=$(psql_db -tA -c "SELECT count(*) FROM unnest(ARRAY['historial_estado_pedido','historial_estado_item','historial_estado_orden','evento_auditoria']) t WHERE to_regclass('pedidos.'||t) IS NULL")
if [ "$faltan" = "0" ]; then
  psql_db -f /scripts-sql/05_permisos.sql
  echo "Permisos del D07 (script 05) aplicados."
else
  psql_db -c "GRANT SELECT, INSERT, UPDATE ON ALL TABLES IN SCHEMA pedidos TO pedidos_app; GRANT USAGE, SELECT ON ALL SEQUENCES IN SCHEMA pedidos TO pedidos_app; GRANT EXECUTE ON ALL FUNCTIONS IN SCHEMA pedidos TO pedidos_app;"
  echo "Permisos básicos aplicados; faltan $faltan tabla(s) de auditoría para el REVOKE completo del script 05."
fi
```

Mientras no existan las tablas de auditoría e historial, solo se aplican los `GRANT`; cuando existan (apps `auditoria`, `atencion`, `despachos`, `mantenimiento`), aplica el script 05 completo, con el `REVOKE` de `UPDATE`, `DELETE` y `TRUNCATE` sobre ellas (HT02 CA4, RNF12).

Comprobar el resultado:

```bash
docker compose exec db psql -U postgres -d consmin_pedidos_dev -c "\du" -c "\dn" -c "\dx" -c "\dt pedidos.*"
docker compose exec api python manage.py shell -c "from django.db import connection as c; k=c.cursor(); k.execute('select current_user, current_schema()'); print(k.fetchone())"
```

Debe mostrar los roles `pedidos_app` y `pedidos_propietario`, el esquema `pedidos`, las extensiones `unaccent` y `pg_trgm`, las tablas de Django en `pedidos`, y la conexión de la API como `('pedidos_app', 'pedidos')`.

Reiniciar la base desde cero (borra los datos locales):

```bash
docker compose down -v && docker compose up -d db && make migrate
```

Base de referencia para comparar con las migraciones (skill `modelos-desde-er`, HT02): se crea con los scripts 00 a 06 del D07 en una base aparte, igual que `scripts-sql/instalar.sh`, y se compara con `pg_dump --schema-only`.

## 8. Frontend Angular

Angular 17.3 con Node 20, **siempre dentro del contenedor `web`**. Para no repetir, en esta sección `dcw` es un atajo de la terminal:

```bash
dcw() { docker compose run --rm -T --no-deps web "$@"; }
```

> **zsh (macOS).** zsh no separa en palabras el contenido de una variable. Escribe cada comando `ng` completo; un `for g in "service core/auth/auth" …; do dcw npx ng generate $g; done` falla con «A collection and schematic is required».

### 8.1 Generar el proyecto con Angular CLI

Solo si `frontend/` no tiene aún `angular.json`. El CLI genera en una carpeta temporal dentro del contenedor (Node 20) y se copia el resultado:

```bash
mkdir -p /tmp/ng-nuevo
docker compose run --rm -T --no-deps -v /tmp/ng-nuevo:/work -w /work web \
  npx --yes @angular/cli@17.3.17 new frontend --directory out \
  --routing --style scss --ssr false --skip-git --skip-install --strict
cp -R /tmp/ng-nuevo/out/. frontend/        # no pisa el README: bórralo antes si ya existe uno propio
rm -rf /tmp/ng-nuevo
```

Después se instalan las dependencias en el volumen de `node_modules`:

```bash
dcw npm install --no-audit --no-fund
dcw npx ng version               # Angular CLI 17.3.17, Node 20.x
```

### 8.2 Bibliotecas (las de la tesis)

```bash
dcw npx ng add @angular/material@17.3.10 --skip-confirmation --theme=custom --typography --animations=enabled
dcw npx ng add @angular/pwa@17.3.17 --skip-confirmation
dcw npm install --no-audit --no-fund idb@8.0.3
dcw npx ng add @angular-eslint/schematics@17.5.3 --skip-confirmation
dcw npm install --no-audit --no-fund --save-dev prettier@3.3.3
```

> `--typography` va **sin** `=true`: con `=true` el CLI lo lee como texto y falla con «Data path "/typography" must be boolean».

### 8.3 Configuración (igual a la tesis)

`frontend/.prettierrc.json`:

```json
{
  "printWidth": 110,
  "singleQuote": true,
  "trailingComma": "all",
  "overrides": [{ "files": "*.html", "options": { "parser": "angular" } }]
}
```

`frontend/.prettierignore`: `dist`, `coverage`, `.angular`, `node_modules` (uno por línea).

`frontend/.eslintrc.json`: dentro del bloque de `*.ts`, además de los selectores de componente y directiva con prefijo `app`, deja estas reglas:

```json
"@angular-eslint/prefer-on-push-component-change-detection": "error",
"@typescript-eslint/no-explicit-any": "error",
"@typescript-eslint/explicit-member-accessibility": ["error", { "accessibility": "no-public" }],
"@typescript-eslint/no-unused-vars": ["error", { "argsIgnorePattern": "^_" }]
```

y `"ignorePatterns": ["projects/**/*", "dist/**/*", "coverage/**/*"]`.

`frontend/package.json`, sección `scripts`:

```json
"start": "ng serve",
"build": "ng build",
"test": "ng test",
"test:ci": "ng test --watch=false --browsers=ChromeHeadlessCI --code-coverage",
"lint": "ng lint",
"format": "prettier --write \"src/**/*.{ts,html,scss,json}\"",
"format:check": "prettier --check \"src/**/*.{ts,html,scss,json}\""
```

Y `"engines": { "node": ">=18.19 <21" }`. Además, `frontend/.nvmrc` con el texto `20`.

Karma sin ventana para el CI:

```bash
dcw npx ng generate config karma
```

En `frontend/karma.conf.js`, junto a `browsers: ['Chrome']`, agrega:

```javascript
customLaunchers: {
  ChromeHeadlessCI: { base: 'ChromeHeadless', flags: ['--no-sandbox'] },
},
```

En `angular.json`, `architect.serve.options` lleva `"proxyConfig": "proxy.conf.json"` y `architect.test.options` lleva `"karmaConfig": "karma.conf.js"`.

### 8.4 Proxy hacia la API

`frontend/proxy.conf.json`. El destino es el **servicio `api` de Docker**, no `localhost`:

```json
{
  "/api": { "target": "http://api:8000", "secure": false, "changeOrigin": true },
  "/media": { "target": "http://api:8000", "secure": false, "changeOrigin": true }
}
```

Por eso `DJANGO_ALLOWED_HOSTS` del `.env` incluye `api`.

### 8.5 Estructura (D06 §8)

```bash
mkdir -p frontend/src/app/core/{autorizacion,errores,guards,http,layout,sesion} \
         frontend/src/app/{models,shared,testing,offline,notificaciones-push} \
         frontend/src/app/features/{auth,catalogos,pedidos,atencion,despachos,mantenimiento,reportes-bandeja} \
         frontend/src/styles
```

Las piezas de `core/`, `shared/` y `src/styles/` se tomaron del frontend de la tesis LogisticaMinera y se adaptaron (ADR-21); el mapa de cada carpeta está en `frontend/src/app/LEEME.md`. Una pieza nueva se genera con el CLI en su carpeta, por ejemplo:

```bash
dcw npx ng generate interceptor core/http/nombre-del-interceptor --functional
```

Los guards generados traen `(route, state) =>` sin usar; con la regla `no-unused-vars` fallan el lint, así que déjalos como `() => true` hasta implementarlos. El componente raíz (`app.component.ts`) necesita `changeDetection: ChangeDetectionStrategy.OnPush`.

El sistema visual (colores del D05 §6 con las correcciones de §10, fuentes, letra, espacios y piezas comunes) está en `frontend/src/styles/`, dividido por tema, y lo reúne `styles.scss`. Detalle en `docs/arquitectura/diseno/interfaces-frontend.md` §2.

Los componentes de cada pantalla se generan cuando su caso de uso entra al sprint (skill `feature-angular`):

```bash
dcw npx ng generate component features/pedidos/pages/nuevo-pedido --change-detection OnPush
```

### 8.6 Levantar y comprobar

```bash
docker compose up -d web
make front-format && make front-lint && make front-test
dcw npm run build
```

Abre <http://localhost:4200>. `web` ejecuta `npm install` y luego `ng serve` con `--poll`, que detecta los cambios de archivos aunque estén en una carpeta compartida con macOS.

## 9. Calidad: estilo y pruebas

Todo corre dentro de los contenedores, igual que en el CI. Con la API levantada (`make up`):

```bash
make lint            # ruff check y ruff format --check (backend)
make test            # pytest con cobertura (backend)
make front-lint      # ESLint y Prettier (frontend)
make front-test      # Karma + Jasmine con Chromium sin ventana (frontend)
make docs            # validador de documentación y trazabilidad
make check           # todo lo anterior
```

Estado verificado el 17/12/2026: `ruff` sin errores, `pytest` 4 pruebas en verde, `ng lint` y Prettier sin hallazgos, `ng test` 9 pruebas en verde, `ng build` correcto y `manage.py check` sin problemas.

## 10. Integración continua

```bash
mkdir -p .github/workflows

cat > .github/workflows/backend.yml <<'EOF'
name: Backend
on:
  pull_request:
    paths: ["backend/**", ".github/workflows/backend.yml"]
  push:
    branches: [main]
    paths: ["backend/**", ".github/workflows/backend.yml"]
permissions:
  contents: read
jobs:
  calidad:
    runs-on: ubuntu-latest
    services:
      postgres:
        image: postgres:16
        env:
          POSTGRES_USER: postgres
          POSTGRES_PASSWORD: ci
          POSTGRES_DB: consmin_ci
        ports: ["5432:5432"]
        options: >-
          --health-cmd "pg_isready -U postgres" --health-interval 5s --health-timeout 5s --health-retries 10
    defaults:
      run:
        working-directory: backend
    env:
      DJANGO_SETTINGS_MODULE: config.settings.test
      DJANGO_SECRET_KEY: clave-solo-para-ci
      DB_HOST: localhost
      DB_NAME: consmin_ci
      DB_USER: postgres
      DB_PASSWORD: ci
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with:
          python-version: "3.12"
          cache: pip
          cache-dependency-path: backend/requirements/*.txt
      - run: pip install -r requirements/dev.txt
      - run: PGPASSWORD=ci psql -h localhost -U postgres -d consmin_ci -v ON_ERROR_STOP=1 -v clave_propietario=ci -v clave_app=ci -f ../docs/arquitectura/base-de-datos/scripts-sql/00_esquema_y_roles.sql
      - run: ruff format --check .
      - run: ruff check .
      - run: python manage.py makemigrations --check --dry-run
      - run: pytest --cov=common --cov=apps
EOF

cat > .github/workflows/frontend.yml <<'EOF'
name: Frontend
on:
  pull_request:
    paths: ["frontend/**", ".github/workflows/frontend.yml"]
  push:
    branches: [main]
    paths: ["frontend/**", ".github/workflows/frontend.yml"]
permissions:
  contents: read
jobs:
  calidad:
    runs-on: ubuntu-latest
    defaults:
      run:
        working-directory: frontend
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-node@v4
        with:
          node-version-file: frontend/.nvmrc
          cache: npm
          cache-dependency-path: frontend/package-lock.json
      - run: npm ci
      - run: npm run format:check
      - run: npm run lint
      - run: npm run test:ci
      - run: npm run build
EOF

cat > .github/workflows/docs.yml <<'EOF'
name: Documentación
on:
  pull_request:
    paths: ["docs/**", "skills/**", "scripts/docs/**", "AGENTS.md"]
  push:
    branches: [main]
permissions:
  contents: read
jobs:
  validar:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with:
          python-version: "3.12"
      - run: python3 scripts/docs/validar_docs.py
EOF

```

> `frontend/.nvmrc` (con `20`) lo creó el paso 8.1; el workflow lee de ahí la versión de Node.

## 11. Git: primer commit

```bash
git init -b main
git add .
git status                      # comprueba que .env, .venv y node_modules NO aparecen
git commit -m "chore(ht01): estructura del monorepo, entorno Docker y CI"
gh repo create <usuario>/consmin-pedidos --private --source . --push   # o crea el repositorio en GitHub y haz git remote add + git push
git switch -c chore/ht01-entorno   # siguientes cambios de la HT01 (nombres: convenciones.md)
```

## 12. Uso diario

El `Makefile` de la raíz tiene los atajos (la lista completa está en el propio archivo):

| Quiero | Comando |
|---|---|
| Empezar el día | `make up` |
| Ver el estado | `make ps` |
| Ver errores | `make logs` |
| Aplicar migraciones | `make migrate` |
| Consola de Django | `make shell` |
| Formatear el backend / el frontend | `make format` / `make front-format` |
| Instalar una dependencia nueva del frontend | `docker compose run --rm --no-deps web npm install <paquete>` |
| Reconstruir tras cambiar `requirements` | `make build && make up` |
| Terminar | `make down` |

Cuando cambias `backend/requirements/*.txt` hay que reconstruir la imagen de la API; el frontend instala solo al arrancar el contenedor.

## 13. Verificación de la HT01

- [x] Versiones de la sección 2 en los contenedores: Python 3.12, Django 5.2, Node 20, Angular 17.3.
- [x] `docker compose up -d` levanta `db`, `api` y `web`; `/api/docs/` responde en el 8000 y por el proxy del 4200.
- [x] `make migrate` termina sin errores; el esquema `pedidos` existe y la API se conecta como `pedidos_app`.
- [x] `ruff`, `pytest`, `ng lint`, `prettier`, `ng test` y `ng build` en verde.
- [x] `pywebpush` fijado en `base.txt` (`2.5.0`).
- [ ] Los tres workflows de CI en verde en GitHub (CA2): se crean en el paso 10 y se comprueban al subir el repositorio.
- [ ] `git status` no muestra `.env`; ningún secreto en el repositorio (CA3).
- [ ] Un clon limpio se levanta solo con el README y esta guía (CA1): `cp .env.example .env`, completar claves, `docker compose build`, `docker compose up -d db`, `make migrate`, `docker compose up -d`.

## 14. Problemas frecuentes

| Síntoma | Causa | Solución |
|---|---|---|
| `Cannot connect to the Docker daemon` o `docker.sock: no such file` | Docker Desktop cerrado | `open -a Docker` y espera a que diga «Running» |
| `port is already allocated` o `address already in use` en el 5432 | Hay un PostgreSQL local | El Compose ya usa el 5433; si también está ocupado, cámbialo en `docker-compose.yml` |
| `role "pedidos_app" does not exist` | El volumen de la base existía antes de que corriera el script de inicio | `docker compose down -v` y vuelve a levantar `db` |
| `password authentication failed` | Claves del `.env` distintas de las usadas al crear el volumen | Corrige `.env` y reinicia la base con `down -v` |
| `permission denied for table ...` en la API | Tablas nuevas sin permisos para `pedidos_app` | `make migrate` los vuelve a aplicar |
| `Invalid HTTP_HOST header: 'api:8000'` | `api` falta en `DJANGO_ALLOWED_HOSTS` | Agrégalo en `.env` y reinicia `api` |
| `ImproperlyConfigured: Set the DJANGO_SECRET_KEY` | Falta `.env` o la variable | `cp .env.example .env` y complétalo |
| Dos `SECRET_KEY` y faltan `DATABASES` | `base.py` mezclado con el archivo generado por Django | Reemplázalo completo (paso 5.4) |
| `A collection and schematic is required` | zsh no separó las palabras de una variable | Escribe cada comando `ng generate` completo |
| `Data path "/typography" must be boolean` | `--typography=true` | Usa `--typography` sin valor |
| Lint: `'route' is defined but never used` | Guards generados con argumentos sin usar | Déjalos como `() => true` |
| El frontend tarda o falla al arrancar | Cambió `package.json` | `docker compose restart web` |
| Quiero ver qué Python o Node se usan | — | `docker compose exec api python --version`; `docker compose run --rm --no-deps web node --version` |

