"""ClaveDefinitiva: con una contraseña temporal solo se puede cambiarla o cerrar sesión (CA3.4)."""

from rest_framework.permissions import BasePermission


class ClaveDefinitiva(BasePermission):
    """Tras un restablecimiento el usuario tiene `debe_cambiar_clave`. Mientras sea verdadero,
    la API solo admite las acciones que la vista lista en `acciones_con_clave_temporal`."""

    message = "Debe cambiar su contraseña temporal antes de continuar."

    def has_permission(self, request, view):
        usuario = request.user
        if not (usuario and usuario.is_authenticated and usuario.debe_cambiar_clave):
            return True
        return getattr(view, "action", None) in getattr(view, "acciones_con_clave_temporal", ())
