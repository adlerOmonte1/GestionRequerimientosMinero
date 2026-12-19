"""Reglas de los usuarios que no necesitan la base de datos (CU-01.2, CU-01.3)."""

import re
import secrets
import string

from common.excepciones import ValidacionNegocio

_USERNAME_VALIDO = re.compile(r"^[a-z0-9._-]{3,50}$")

# Sin letras ni números que se confunden al leerlos o dictarlos: 0/O, 1/l/I.
_LETRAS = "".join(letra for letra in string.ascii_letters if letra not in "lIO")
_NUMEROS = "".join(cifra for cifra in string.digits if cifra not in "01")
_ALFABETO_DE_LA_CLAVE_TEMPORAL = _LETRAS + _NUMEROS

LARGO_DE_LA_CLAVE_TEMPORAL = 12


def normalizar_username(texto: str) -> str:
    """Minúsculas y sin espacios en los extremos. Ejemplo: '  JPerez ' → 'jperez'."""
    return texto.strip().lower()


def validar_username(username: str) -> None:
    """Ejemplo: 'jperez' es válido; 'ab', 'con espacio' y 'tilde-ñ' lanzan ValidacionNegocio."""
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


def generar_clave_temporal() -> str:
    """Clave aleatoria con letras y números. Ejemplo: 'k7Hq9TzWb4Xe'. Usa `secrets`, no `random`."""
    while True:
        simbolos = [
            secrets.choice(_ALFABETO_DE_LA_CLAVE_TEMPORAL)
            for _ in range(LARGO_DE_LA_CLAVE_TEMPORAL)
        ]
        clave = "".join(simbolos)
        tiene_numero = any(simbolo.isdigit() for simbolo in clave)
        tiene_letra = any(simbolo.isalpha() for simbolo in clave)
        if tiene_numero and tiene_letra:
            return clave
