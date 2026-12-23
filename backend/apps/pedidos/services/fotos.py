"""Fotos de los ítems (CU-02.1 CA1.5): el peso máximo es un parámetro del sistema."""

from apps.catalogos.services.parametros import leer_parametro
from common.fotos import validar_archivo_de_foto


def validar_foto(archivo, campo: str) -> None:
    """CU-02.1 CA1.5. El parámetro `foto_tamano_max_kb` (1024 → 1 MB)."""
    validar_archivo_de_foto(archivo, campo, leer_parametro("foto_tamano_max_kb"))
