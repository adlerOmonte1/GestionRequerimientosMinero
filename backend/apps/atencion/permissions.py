"""Autorización de la atención: todo es del Personal de Oficina (RNF11). La clase del perfil está
en `common/permisos.py`, la única definición de la matriz."""

from rest_framework.permissions import IsAuthenticated

from common.permisos import ClaveDefinitiva, PuedeAtenderPedidos


def permisos_de_atencion() -> list:
    return [IsAuthenticated(), ClaveDefinitiva(), PuedeAtenderPedidos()]
