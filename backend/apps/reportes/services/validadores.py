"""Validaciones de los reportes · HU10 · CU-10.1."""

from common.excepciones import ValidacionNegocio

MENSAJE_RANGO = "La fecha de inicio es posterior a la fecha final."


def validar_rango(desde, hasta) -> None:
    """CU-10.1 CA1.3. (2/12, 1/12) se rechaza; con un extremo abierto no hay nada que comparar."""
    if desde is not None and hasta is not None and desde > hasta:
        raise ValidacionNegocio(MENSAJE_RANGO, "desde")
