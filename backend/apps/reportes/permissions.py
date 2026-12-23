"""Autorización de los reportes: solo el Administrador (RF51 a RF53). La matriz está en
`common/permisos.py`."""

from rest_framework.permissions import IsAuthenticated

from common.permisos import ClaveDefinitiva, PuedeVerReportes

PERMISOS_DE_REPORTES = [IsAuthenticated, ClaveDefinitiva, PuedeVerReportes]
