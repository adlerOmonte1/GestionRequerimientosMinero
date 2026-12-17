"""Clave temporal que entrega el Administrador al crear o restablecer un usuario (RF04, CA3.4)."""

import secrets
import string

# Sin letras ni números que se confunden al leerlos o dictarlos: 0/O, 1/l/I.
_LETRAS = "".join(c for c in string.ascii_letters if c not in "lIO")
_NUMEROS = "".join(c for c in string.digits if c not in "01")
_ALFABETO = _LETRAS + _NUMEROS


def generar_clave_temporal(largo: int = 12) -> str:
    """Clave aleatoria con letras y números. Ejemplo: 'k7Hq9TzWb4Xe'. Usa `secrets`, no `random`."""
    while True:
        clave = "".join(secrets.choice(_ALFABETO) for _ in range(largo))
        if any(c.isdigit() for c in clave) and any(c.isalpha() for c in clave):
            return clave
