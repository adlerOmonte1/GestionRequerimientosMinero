"""Autenticación y permisos de la API: cookie de sesión con CSRF (ADR-09), perfil (RNF11) y
clave temporal (CA3.4)."""

from drf_spectacular.extensions import OpenApiAuthenticationExtension
from rest_framework import exceptions
from rest_framework.authentication import SessionAuthentication
from rest_framework.permissions import BasePermission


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


class CsrfObligatorio(BasePermission):
    """Exige el token CSRF en una ruta pública. Se declara junto a AllowAny:

    def get_permissions(self):
        return [AllowAny(), CsrfObligatorio()]   # solo en la acción de iniciar sesión
    """

    def has_permission(self, request, view) -> bool:
        exigir_csrf(request)
        return True


class ClaveDefinitiva(BasePermission):
    """Tras un restablecimiento el usuario tiene `debe_cambiar_clave`. Mientras sea verdadero,
    la API solo admite las acciones que la vista lista en `acciones_con_clave_temporal`."""

    message = "Debe cambiar su contraseña temporal antes de continuar."

    def has_permission(self, request, view):
        usuario = request.user
        if not (usuario and usuario.is_authenticated and usuario.debe_cambiar_clave):
            return True
        return getattr(view, "action", None) in getattr(view, "acciones_con_clave_temporal", ())


class PermisoPorPerfil(BasePermission):
    """La vista declara qué perfiles pueden usarla:

        perfiles_permitidos = {"ADMINISTRADOR"}                 # toda la vista
        perfiles_por_accion = {"list": {"OFICINA", "ADMINISTRADOR"}}   # por acción; gana

    Sin ninguna de las dos, solo exige sesión. No importa los modelos de cuentas: usa
    `usuario.rol.nombre`, para que `common` no dependa de ninguna app.
    """

    message = "Su perfil no tiene permiso para esta operación."

    def has_permission(self, request, view):
        perfiles = getattr(view, "perfiles_por_accion", {}).get(
            getattr(view, "action", None), getattr(view, "perfiles_permitidos", None)
        )
        if perfiles is None:
            return True
        usuario = request.user
        return bool(usuario and usuario.is_authenticated and usuario.rol.nombre in perfiles)


class SesionConCookieExtension(OpenApiAuthenticationExtension):
    """Le explica a OpenAPI cómo se autentica la API: con la cookie de sesión de Django."""

    target_class = "common.permisos.SesionConCookie"
    name = "sesionCookie"

    def get_security_definition(self, auto_schema):
        return {"type": "apiKey", "in": "cookie", "name": "sessionid"}
