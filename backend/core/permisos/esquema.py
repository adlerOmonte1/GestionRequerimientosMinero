"""Le explica a OpenAPI cómo se autentica la API: con la cookie de sesión de Django (ADR-09)."""

from drf_spectacular.extensions import OpenApiAuthenticationExtension


class SesionConCookieExtension(OpenApiAuthenticationExtension):
    target_class = "core.permisos.autenticacion.SesionConCookie"
    name = "sesionCookie"

    def get_security_definition(self, auto_schema):
        return {"type": "apiKey", "in": "cookie", "name": "sessionid"}
