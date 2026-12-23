"""Autorización de mantenimiento por acción (RNF11). Las clases están en `common/permisos.py`, la
única definición de la matriz; aquí solo se elige cuál aplica.

- Ver órdenes, equipos, historial y ubicación: los tres perfiles.
- Reportar una falla: unidad minera. Registrar equipos: unidad minera y oficina.
- Cambiar de etapa: oficina o unidad minera (el servicio exige el perfil de cada evento).
- Dar de baja: oficina. Ver los tiempos: oficina y Administrador.
"""

from rest_framework.permissions import IsAuthenticated

from common.permisos import (
    ClaveDefinitiva,
    PuedeCambiarEtapas,
    PuedeDarDeBajaEquipos,
    PuedeRegistrarEquipos,
    PuedeReportarFallas,
    PuedeVerTiempos,
)

PERMISOS_DE_LA_ORDEN = {
    "create": [PuedeReportarFallas],
    "cambiar_etapa": [PuedeCambiarEtapas],
    "dar_de_baja": [PuedeDarDeBajaEquipos],
    "tiempos": [PuedeVerTiempos],
}
PERMISOS_DEL_EQUIPO = {"create": [PuedeRegistrarEquipos]}


def permisos_de_la_orden(accion: str) -> list:
    propios = PERMISOS_DE_LA_ORDEN.get(accion, [])
    return [permiso() for permiso in [IsAuthenticated, ClaveDefinitiva, *propios]]


def permisos_del_equipo(accion: str) -> list:
    propios = PERMISOS_DEL_EQUIPO.get(accion, [])
    return [permiso() for permiso in [IsAuthenticated, ClaveDefinitiva, *propios]]
