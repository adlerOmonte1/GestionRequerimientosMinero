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
    # Proyecto: núcleo y una app por módulo (docs/arquitectura/estructura/estructura-monorepo.md)
    "common",
    "apps.cuentas",
    "apps.catalogos",
    "apps.pedidos",
    "apps.atencion",
    "apps.despachos",
    "apps.mantenimiento",
    "apps.notificaciones",
    "apps.auditoria",
    "apps.reportes",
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
AUTH_USER_MODEL = "cuentas.Usuario"  # usuarios propios del sistema (ADR-18)

AUTH_PASSWORD_VALIDATORS = [
    {"NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator"},
    {"NAME": "django.contrib.auth.password_validation.MinimumLengthValidator"},
    {"NAME": "django.contrib.auth.password_validation.CommonPasswordValidator"},
    {"NAME": "django.contrib.auth.password_validation.NumericPasswordValidator"},
]

# Los índices del D07 llevan nombres de hasta 63 caracteres (el límite de PostgreSQL), por ejemplo
# ix_parametro_sistema_usuario_actualizacion. Django avisa a partir de 30 por compatibilidad con
# otras bases; este sistema solo usa PostgreSQL y compara los nombres con el D07.
SILENCED_SYSTEM_CHECKS = ["models.E034"]

# Idioma y hora (D06 §7.4, CG7): se guarda en UTC y se muestra en hora de Lima
LANGUAGE_CODE = "es-pe"  # propuesta de esta base: mensajes en español
TIME_ZONE = "America/Lima"
USE_I18N = True
USE_TZ = True

STATIC_URL = "static/"
STATIC_ROOT = BASE_DIR / "staticfiles"
# Web Push (ADR-06). Un par por entorno: `manage.py generar_claves_vapid`. Sin claves no hay avisos
# en el teléfono, pero la bandeja sigue funcionando.
VAPID_PUBLIC_KEY = env("VAPID_PUBLIC_KEY", default="")
VAPID_PRIVATE_KEY = env("VAPID_PRIVATE_KEY", default="")
VAPID_SUBJECT = env("VAPID_SUBJECT", default="")

MEDIA_URL = "media/"
MEDIA_ROOT = BASE_DIR / "media"  # volumen media (ADR-16)

# API REST (D06 §7.4, ADR-09)
REST_FRAMEWORK = {
    "DEFAULT_AUTHENTICATION_CLASSES": [
        "common.permisos.SesionConCookie"
    ],  # sesión en cookie; 401 sin sesión
    "DEFAULT_PERMISSION_CLASSES": [
        "rest_framework.permissions.IsAuthenticated",
        "common.permisos.ClaveDefinitiva",  # con clave temporal solo se puede cambiarla (CA3.4)
    ],
    "DEFAULT_PAGINATION_CLASS": "rest_framework.pagination.PageNumberPagination",
    "PAGE_SIZE": 20,
    "DEFAULT_FILTER_BACKENDS": ["django_filters.rest_framework.DjangoFilterBackend"],
    "DEFAULT_SCHEMA_CLASS": "drf_spectacular.openapi.AutoSchema",
    # respuestas de error uniformes (D08 §3.3)
    "EXCEPTION_HANDLER": "common.manejador_errores.manejar_errores",
}

SPECTACULAR_SETTINGS = {
    "TITLE": "API · Pedidos y despachos mina–oficina",
    "VERSION": "0.1.0",
    "SERVE_INCLUDE_SCHEMA": False,
    # Varios modelos tienen «estado» o «tipo»: cada lista de valores con su nombre en el esquema.
    "ENUM_NAME_OVERRIDES": {
        "EstadoDePedidoEnum": "apps.pedidos.models.Pedido.ESTADOS",
        "EstadoDeItemEnum": "apps.pedidos.models.PedidoItem.ESTADOS",
        "TipoDePedidoEnum": "apps.pedidos.models.Pedido.TIPOS",
        "TipoDeAvisoEnum": "apps.notificaciones.models.Notificacion.TIPOS",
        "EstadoDeOrdenEnum": "apps.mantenimiento.models.OrdenMantenimiento.ESTADOS",
        "EstadoDeDespachoEnum": "apps.despachos.models.Despacho.ESTADOS",
        "SentidoDeDespachoEnum": "apps.despachos.models.Despacho.SENTIDOS",
        "EstadoDeRecepcionEnum": "apps.despachos.models.DespachoDetalle.ESTADOS_DE_RECEPCION",
    },
}

# Sesión y CSRF (D06 §13)
SESSION_COOKIE_HTTPONLY = True
SESSION_COOKIE_SAMESITE = "Lax"
CSRF_COOKIE_SAMESITE = "Lax"
SESSION_COOKIE_AGE = 480 * 60  # la sesión vence tras 480 minutos sin actividad (RNF22, CA1.5)
SESSION_SAVE_EVERY_REQUEST = (
    True  # cada petición renueva el plazo: es inactividad, no duración total
)

# Bloqueo por intentos fallidos (RNF22, CA1.3).
# PENDIENTE: pasan a parametro_sistema (intentos_fallidos_bloqueo y bloqueo_duracion_min)
# en el módulo 2.
INTENTOS_FALLIDOS_BLOQUEO = 5
BLOQUEO_DURACION_MIN = 30
