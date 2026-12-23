"""Pedir la reposición de lo que llegó observado · HU06 CA3 · CU-06.3 · RF31 (GenerarReposicion
del D08).

Secuencia: docs/modulos/M05-recepcion-faltantes/diagramas/secuencia/CU-06.3-*
"""

from django.db import transaction

from apps.atencion.services import traslado
from apps.despachos.models import Despacho
from common.eventos import PublicadorEventos, publicador_global
from common.excepciones import ValidacionNegocio
from common.reloj import Reloj, reloj_del_sistema

from .eventos import evento_de_reposicion
from .recepcion import exigir_sede_de_destino

MENSAJE_ITEM_AJENO = "Ese ítem no viajó en este despacho."


def solicitar_reposicion(
    despacho: Despacho,
    item_id: int,
    autor,
    *,
    publicador: PublicadorEventos = publicador_global,
    reloj: Reloj = reloj_del_sistema,
):
    """HU06 CA3.1, CA3.2 y CA3.4: devuelve la línea nueva, en REGISTRADO."""
    exigir_sede_de_destino(despacho, autor)
    with transaction.atomic():
        detalle = despacho.detalles.filter(pedido_item_id=item_id).first()
        if detalle is None:
            raise ValidacionNegocio(MENSAJE_ITEM_AJENO, campo="reponer")
        original = traslado.bloquear_items([item_id])[0]
        observacion = detalle.comentario_recepcion
        nuevo = traslado.pedir_reposicion(original, observacion, autor, reloj.ahora())
        publicador.publicar(evento_de_reposicion(nuevo, original, observacion, autor))
    return nuevo
