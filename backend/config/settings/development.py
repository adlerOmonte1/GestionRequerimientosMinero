"""Local con Docker Compose (D06 §10.1)."""

from .base import *  # noqa: F401,F403

DEBUG = True

# El servidor de Angular (:4200) reenvía /api a la API con otro Host (api:8000). Django compara el
# Origin del navegador con el Host y rechazaría el CSRF; aquí se declara de confianza solo en local.
# En producción el frontend y la API comparten dominio, y no hace falta.
CSRF_TRUSTED_ORIGINS = ["http://localhost:4200", "http://127.0.0.1:4200"]
