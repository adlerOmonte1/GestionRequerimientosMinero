"""Fotos de los ítems (ADR-16, CU-02.1 CA1.5): ya llegan comprimidas del teléfono; aquí se
comprueban el peso y que sean de verdad una imagen."""

from PIL import Image, UnidentifiedImageError

from apps.catalogos.services.parametros import leer_parametro
from common.excepciones import ValidacionNegocio

FORMATOS_ADMITIDOS = {"JPEG", "PNG", "WEBP"}
MENSAJE_FOTO_PESADA = "La foto no puede pesar más de {megas} MB."
MENSAJE_FOTO_NO_ES_IMAGEN = "La foto debe ser una imagen JPG, PNG o WebP."


def validar_foto(archivo, campo: str) -> None:
    """CU-02.1 CA1.5. El peso máximo es el parámetro `foto_tamano_max_kb` (1024 → 1 MB)."""
    maximo_en_kb = leer_parametro("foto_tamano_max_kb")
    if archivo.size > maximo_en_kb * 1024:
        megas = f"{maximo_en_kb / 1024:g}"
        raise ValidacionNegocio(MENSAJE_FOTO_PESADA.format(megas=megas), campo=campo)
    try:
        with Image.open(archivo) as imagen:
            imagen.verify()
            formato = imagen.format
    except (UnidentifiedImageError, OSError, SyntaxError) as error:
        raise ValidacionNegocio(MENSAJE_FOTO_NO_ES_IMAGEN, campo=campo) from error
    if formato not in FORMATOS_ADMITIDOS:
        raise ValidacionNegocio(MENSAJE_FOTO_NO_ES_IMAGEN, campo=campo)
    archivo.seek(0)  # `verify` lee el archivo: se deja listo para guardarlo
