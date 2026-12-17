"""Reglas de negocio de los usuarios (CU-01.2), sin base de datos."""

import re

from core.errores import ValidacionNegocio

_USERNAME_VALIDO = re.compile(r"^[a-z0-9._-]{3,50}$")


def normalizar_username(texto: str) -> str:
    """Minúsculas y sin espacios en los extremos.

    Ejemplo: '  JPerez ' → 'jperez'.
    """
    return texto.strip().lower()


def validar_username(username: str) -> None:
    if not _USERNAME_VALIDO.match(username):
        raise ValidacionNegocio(
            "El nombre de usuario debe tener de 3 a 50 caracteres: letras sin tilde, números, "
            "punto, guion o guion bajo.",
            campo="username",
        )


def exigir_otro_administrador(administradores_restantes: int) -> None:
    """CA2.5: no se puede dejar al sistema sin un Administrador activo."""
    if administradores_restantes == 0:
        raise ValidacionNegocio(
            "No se puede desactivar ni cambiar el perfil del único Administrador activo."
        )
