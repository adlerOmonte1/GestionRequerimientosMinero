"""Autorización de las notificaciones: cualquier perfil, cada quien sobre lo suyo (la consulta ya
viene filtrada por usuario)."""

from rest_framework.permissions import IsAuthenticated

from common.permisos import ClaveDefinitiva

PERMISOS_DE_NOTIFICACIONES = [IsAuthenticated, ClaveDefinitiva]
