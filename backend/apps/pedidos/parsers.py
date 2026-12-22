"""Un pedido con fotos llega como `multipart/form-data`: el campo `pedido` trae el JSON y cada foto
va en `foto_<posición del ítem>` (`foto_0`, `foto_1`…). Al editar un ítem, la foto va en `foto`.
Así el JSON no crece con las imágenes en base64 (RNF05)."""

import json

from rest_framework.exceptions import ParseError
from rest_framework.parsers import DataAndFiles, MultiPartParser


class PedidoConFotosParser(MultiPartParser):
    def parse(self, stream, media_type=None, parser_context=None):
        formulario = super().parse(stream, media_type, parser_context)
        try:
            contenido = json.loads(formulario.data.get("pedido") or "{}")
        except json.JSONDecodeError as error:
            raise ParseError("El campo «pedido» no es un JSON válido.") from error
        for posicion, item in enumerate(contenido.get("items") or []):
            foto = formulario.files.get(f"foto_{posicion}")
            if foto is not None:
                item["foto"] = foto
        if "foto" in formulario.files:
            contenido["foto"] = formulario.files["foto"]
        return DataAndFiles(contenido, {})
