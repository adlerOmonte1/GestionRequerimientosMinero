"""Fotos que llegan del teléfono (ADR-16): ya comprimidas; aquí se comprueban el peso y que sean
de verdad una imagen. Cada app pasa el peso máximo, que es un parámetro del sistema."""

from PIL import Image, UnidentifiedImageError

from common.excepciones import ValidacionNegocio

FORMATOS_ADMITIDOS = {"JPEG", "PNG", "WEBP"}
MENSAJE_FOTO_PESADA = "La foto no puede pesar más de {megas} MB."
MENSAJE_FOTO_NO_ES_IMAGEN = "La foto debe ser una imagen JPG, PNG o WebP."


def validar_archivo_de_foto(archivo, campo: str, maximo_en_kb: int) -> None:
    """Ejemplo: (archivo de 2 MB, 'foto', 1024) → ValidacionNegocio en el campo «foto»."""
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
