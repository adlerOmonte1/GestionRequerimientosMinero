"""Ajustar la salida de un despacho · HU05 CA2.8 · CU-05.2 (ConfirmarSalida del D08)."""

from datetime import datetime

from django.db import transaction

from apps.despachos.models import Despacho
from apps.despachos.repositories import DespachoRepositorio
from common.eventos import Accion, PublicadorEventos, publicador_global
from common.reloj import Reloj, reloj_del_sistema
from common.validadores import exigir_version

from .estados import exigir_que_no_haya_recepciones
from .eventos import evento_de_despacho


def ajustar_salida(
    despacho: Despacho,
    fecha_hora_salida: datetime,
    autor,
    *,
    version: int,
    publicador: PublicadorEventos = publicador_global,
    reloj: Reloj = reloj_del_sistema,
) -> Despacho:
    """HU05 CA2.8: solo en tránsito y sin recepciones; queda en la auditoría."""
    with transaction.atomic():
        despacho = DespachoRepositorio.bloquear(despacho.pk)
        exigir_version(despacho, version)
        exigir_que_no_haya_recepciones(despacho)
        anterior = despacho.fecha_hora_salida
        despacho.fecha_hora_salida = fecha_hora_salida
        despacho.version += 1
        despacho.save(update_fields=["fecha_hora_salida", "version"])
        publicador.publicar(
            evento_de_despacho(
                "SalidaAjustada",
                Accion.MODIFICAR,
                despacho,
                autor,
                valores_anteriores={"fecha_hora_salida": anterior.isoformat()},
                valores_nuevos={"fecha_hora_salida": fecha_hora_salida.isoformat()},
            )
        )
    return despacho
