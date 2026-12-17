"""Lo que devuelven los casos de uso que entregan una clave temporal."""

from dataclasses import dataclass

from apps.cuentas.models import Usuario


@dataclass(frozen=True)
class ResultadoConClaveTemporal:
    """La clave temporal se muestra una sola vez al Administrador.

    Nunca se guarda en claro ni se audita.
    """

    usuario: Usuario
    clave_temporal: str
