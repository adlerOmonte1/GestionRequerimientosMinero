"""Autorización de pedidos por acción. Las clases están en `common/permisos.py`, la única
definición de la matriz; aquí solo se elige cuál aplica.

- Ver la lista, el detalle, la línea de tiempo y las fotos: los tres perfiles.
- Registrar: unidad minera y oficina. Responder consultas: unidad minera.
- Corregir y agregar ítems: el solicitante. Anular: solicitante, quien registró o Administrador.
"""

from rest_framework.permissions import IsAuthenticated

from common.permisos import (
    ClaveDefinitiva,
    EsSolicitanteDelPedido,
    PuedeAnularEsePedido,
    PuedeRegistrarPedidos,
    PuedeResponderConsultas,
)

PERMISOS_POR_ACCION = {
    "create": [PuedeRegistrarPedidos],
    "agregar_items": [EsSolicitanteDelPedido],
    "partial_update": [EsSolicitanteDelPedido],
    "anular": [PuedeAnularEsePedido],
    "responder": [PuedeResponderConsultas],
}


def permisos_de(accion: str) -> list:
    propios = PERMISOS_POR_ACCION.get(accion, [])
    return [permiso() for permiso in [IsAuthenticated, ClaveDefinitiva, *propios]]
