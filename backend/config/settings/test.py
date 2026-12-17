"""pytest y CI. Usa PostgreSQL 16, igual que producción.

select_for_update y las funciones del D07 no existen en SQLite.
"""

from .base import *  # noqa: F401,F403

DEBUG = False
PASSWORD_HASHERS = ["django.contrib.auth.hashers.MD5PasswordHasher"]  # solo acelera las pruebas
