"""PermisoPorPerfil: el servidor rechaza lo que el perfil no puede hacer (RNF11, CA1.6)."""

from rest_framework.permissions import BasePermission


class PermisoPorPerfil(BasePermission):
    """La vista declara qué perfiles pueden usarla:

        perfiles_permitidos = {"ADMINISTRADOR"}                 # toda la vista
        perfiles_por_accion = {"list": {"OFICINA", "ADMINISTRADOR"}}   # por acción; gana

    Sin ninguna de las dos, solo exige sesión. No importa los modelos de cuentas: usa
    `usuario.rol.nombre`, para que `core` no dependa de ninguna app.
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
