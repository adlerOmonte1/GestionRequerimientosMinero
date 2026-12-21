"""Autorización de catalogos por acción. Las clases de permiso están en `common/permisos.py`, la
única definición de la matriz; aquí solo se decide cuál aplica a cada acción.

- Consultar los catálogos: los tres perfiles.
- Agregar, editar, desactivar y activar valores: el Administrador.
- Agregar talleres: también la Oficina (CU-07.5 CA5.1).
- Parámetros: el Administrador. Vehículos: la Oficina.
"""

from rest_framework.permissions import IsAuthenticated

from common.permisos import ClaveDefinitiva, PuedeGestionarCatalogos

LECTURA = ("list",)


def permisos_de(accion: str, *, permiso_para_agregar=PuedeGestionarCatalogos) -> list:
    if accion in LECTURA or accion is None:
        return [IsAuthenticated(), ClaveDefinitiva()]
    if accion == "create":
        return [IsAuthenticated(), ClaveDefinitiva(), permiso_para_agregar()]
    return [IsAuthenticated(), ClaveDefinitiva(), PuedeGestionarCatalogos()]
