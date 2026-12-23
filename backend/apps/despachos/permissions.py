"""Autorización de los despachos por acción (RNF11). Las clases están en `common/permisos.py`, la
única definición de la matriz; aquí solo se elige cuál aplica.

- Ver la lista y el detalle: los tres perfiles.
- Registrar y recibir: oficina y unidad minera (el servicio comprueba el sentido y la sede).
- Guía: oficina y unidad minera.
- Ajustar la salida: quien registró o la oficina. Anular: además, el Administrador.
"""

from rest_framework.permissions import IsAuthenticated

from common.permisos import (
    ClaveDefinitiva,
    PuedeAjustarEsaSalida,
    PuedeAnularEseDespacho,
    PuedeRegistrarDespachos,
    PuedeVerGuias,
    PuedeVerHistorialDeVehiculos,
)

PERMISOS_DEL_DESPACHO = {
    "create": [PuedeRegistrarDespachos],
    "recepcion": [PuedeRegistrarDespachos],
    "guia": [PuedeVerGuias],
    "confirmar_salida": [PuedeAjustarEsaSalida],
    "anular": [PuedeAnularEseDespacho],
}


def permisos_del_despacho(accion: str) -> list:
    propios = PERMISOS_DEL_DESPACHO.get(accion, [])
    return [permiso() for permiso in [IsAuthenticated, ClaveDefinitiva, *propios]]


def permisos_del_historial_de_vehiculos() -> list:
    return [IsAuthenticated(), ClaveDefinitiva(), PuedeVerHistorialDeVehiculos()]
