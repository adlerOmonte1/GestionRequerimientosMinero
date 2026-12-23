"""Anular un despacho registrado por error · HU05 CA5 · CU-05.5 · RF54 (AnularDespacho del D08).

Secuencia: docs/modulos/M04-despacho-traslado/diagramas/secuencia/CU-05.5-*

No se borra: queda con su código, motivo, autor y fecha (CA5.3).
"""

from django.db import transaction

from apps.atencion.services import traslado
from apps.despachos.models import Despacho
from apps.despachos.repositories import DespachoRepositorio
from apps.mantenimiento.services.ordenes import aplicar_evento_de_despacho
from common.eventos import Accion, PublicadorEventos, publicador_global
from common.reloj import Reloj, reloj_del_sistema
from common.validadores import exigir_version

from .estados import exigir_que_no_haya_recepciones, siguiente_estado_del_despacho
from .eventos import evento_de_despacho
from .validadores import exigir_motivo_de_anulacion_del_despacho


def _devolver_items(despacho: Despacho, autor, momento) -> None:
    """CA5.1 y CA5.4."""
    ids = [fila.pedido_item_id for fila in despacho.detalles.all() if fila.pedido_item_id]
    for item in traslado.bloquear_items(ids):
        traslado.devolver_item_al_almacen(
            item,
            autor,
            despacho_id=despacho.pk,
            comentario=f"Se anuló {despacho.codigo}",
            momento=momento,
        )


def _devolver_equipos(despacho: Despacho, autor, publicador, reloj) -> None:
    """CA5.1: cada equipo vuelve a la etapa en que estaba."""
    for detalle in despacho.detalles.all():
        if detalle.orden_mantenimiento_id is None:
            continue
        aplicar_evento_de_despacho(
            detalle.orden_mantenimiento,
            "anular_despacho",
            autor,
            despacho_id=despacho.pk,
            comentario=f"Se anuló {despacho.codigo}",
            publicador=publicador,
            reloj=reloj,
        )


def anular_despacho(
    despacho: Despacho,
    motivo: str,
    autor,
    *,
    version: int,
    publicador: PublicadorEventos = publicador_global,
    reloj: Reloj = reloj_del_sistema,
) -> Despacho:
    """HU05 CA5.1 a CA5.4: solo en tránsito y sin recepciones, con motivo."""
    motivo = exigir_motivo_de_anulacion_del_despacho(motivo)
    momento = reloj.ahora()
    with transaction.atomic():
        despacho = DespachoRepositorio.bloquear(despacho.pk)
        exigir_version(despacho, version)
        exigir_que_no_haya_recepciones(despacho)
        estado_anterior = despacho.estado
        despacho.estado = siguiente_estado_del_despacho(despacho.estado, "anular")
        despacho.motivo_anulacion = motivo
        despacho.fecha_anulacion = momento
        despacho.usuario_anulacion = autor
        despacho.version += 1
        despacho.save()
        _devolver_items(despacho, autor, momento)
        _devolver_equipos(despacho, autor, publicador, reloj)
        publicador.publicar(
            evento_de_despacho(
                "DespachoAnulado",
                Accion.ANULAR,
                despacho,
                autor,
                motivo=motivo,
                valores_anteriores={"estado": estado_anterior},
                valores_nuevos={"estado": despacho.estado},
            )
        )
    return despacho
