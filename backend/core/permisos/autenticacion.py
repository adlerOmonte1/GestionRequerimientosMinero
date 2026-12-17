"""Autenticación por sesión de Django en cookie, con CSRF (ADR-09)."""

from rest_framework import exceptions
from rest_framework.authentication import SessionAuthentication


class SesionConCookie(SessionAuthentication):
    """Igual que SessionAuthentication, pero sin sesión responde 401 (y no 403), como pide el
    diagrama de secuencia de CU-01.1 (CA1.5): el frontend pide iniciar sesión otra vez."""

    def authenticate_header(self, request):
        return "Session"


def exigir_csrf(request) -> None:
    """Comprueba el token CSRF en una ruta pública (iniciar sesión), donde DRF no lo revisa
    porque aún no hay usuario. Sin esto, un sitio ajeno podría iniciar sesión en nombre de otro."""
    try:
        SessionAuthentication().enforce_csrf(request)
    except exceptions.PermissionDenied as error:
        raise exceptions.PermissionDenied(
            "Falta o no es válido el token de seguridad (CSRF)."
        ) from error
