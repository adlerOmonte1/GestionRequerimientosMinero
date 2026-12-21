"""Errores de negocio (D08 §3.3).

Los servicios lanzan estas excepciones y nunca las de `rest_framework`: las reglas no saben nada de
HTTP. `manejador_errores.py` las traduce a la respuesta de la API.
"""


class ErrorNegocio(Exception):  # noqa: N818 (el nombre viene del D08 §3.3)
    """Base: un error que el sistema entiende y explica al usuario con un mensaje en español."""

    codigo_http = 400

    def __init__(self, mensaje: str, campo: str | None = None):
        super().__init__(mensaje)
        self.mensaje = mensaje
        self.campo = campo  # campo del formulario al que se refiere, si lo hay

    @property
    def nombre(self) -> str:
        return type(self).__name__


class ValidacionNegocio(ErrorNegocio):
    """Falta un dato obligatorio o se rompe una regla del D03."""

    codigo_http = 400


class SinPermiso(ErrorNegocio):
    """El perfil del usuario no puede hacer la operación (RNF11)."""

    codigo_http = 403


class TransicionNoPermitida(ErrorNegocio):
    """La máquina de estados no admite el evento en el estado actual."""

    codigo_http = 409


class ConflictoVersion(ErrorNegocio):
    """Otro usuario cambió el registro después de que este lo vio (RN22)."""

    codigo_http = 409
