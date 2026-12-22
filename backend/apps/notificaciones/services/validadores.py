"""Formato de lo que envía el navegador (ADR-20) · HU08 · CU-08.1."""

from ipaddress import ip_address
from urllib.parse import urlsplit

from common.excepciones import ValidacionNegocio

MENSAJE_DIRECCION_NO_VALIDA = "La dirección de avisos del navegador no es válida."


def _es_direccion_numerica(equipo: str) -> bool:
    try:
        ip_address(equipo)
    except ValueError:
        return False
    return True


def validar_direccion_push(endpoint: str) -> str:
    """HU08 CA1.4. El servidor va a escribir en esta dirección: solo https y un nombre público,
    para que nadie lo haga escribir dentro de su propia red.

    'https://fcm.googleapis.com/fcm/send/abc' pasa; 'http://db:5432' o 'https://10.0.0.1' no.
    """
    partes = urlsplit(endpoint)
    equipo = partes.hostname or ""
    es_interno = "." not in equipo or equipo.endswith((".localhost", ".local", ".internal"))
    if partes.scheme != "https" or es_interno or _es_direccion_numerica(equipo):
        raise ValidacionNegocio(MENSAJE_DIRECCION_NO_VALIDA, campo="endpoint")
    return endpoint
