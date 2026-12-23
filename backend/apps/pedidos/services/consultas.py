"""Responder las consultas de la oficina · HU02 · CU-02.7 · RF12, RN22.

Secuencia: docs/modulos/M02-registro-pedidos/diagramas/secuencia/CU-02.7-*
"""

from django.db import transaction

from apps.pedidos.models import PedidoItem
from apps.pedidos.repositories import ItemRepositorio, PedidoRepositorio
from common.eventos import Accion, PublicadorEventos, publicador_global
from common.excepciones import TransicionNoPermitida, ValidacionNegocio
from common.reloj import Reloj, reloj_del_sistema
from common.validadores import exigir_version, limpiar_texto

from .estado_pedido import recalcular_estado_del_pedido
from .estados import MENSAJE_TRANSICION, siguiente_estado_del_item
from .eventos import evento_de_item
from .historial import registrar_cambio_de_item

MENSAJE_RESPUESTA_VACIA = "Escriba la respuesta."


def responder_consulta(
    item: PedidoItem,
    respuesta: str,
    autor,
    *,
    version: int,
    publicador: PublicadorEventos = publicador_global,
    reloj: Reloj = reloj_del_sistema,
) -> PedidoItem:
    """CU-02.7 CA7.1 a CA7.3: la respuesta queda en el pedido y el ítem vuelve a REGISTRADO."""
    respuesta = limpiar_texto(respuesta)
    if respuesta is None:
        raise ValidacionNegocio(MENSAJE_RESPUESTA_VACIA, campo="respuesta")
    with transaction.atomic():
        pedido = PedidoRepositorio.bloquear(item.pedido_id)
        item = ItemRepositorio.bloquear(item.pk)
        exigir_version(item, version)
        estado_anterior = item.estado
        item.estado = siguiente_estado_del_item(item.estado, "responder")
        consulta = ItemRepositorio.consulta_abierta(item)
        if consulta is None:
            raise TransicionNoPermitida(MENSAJE_TRANSICION)
        consulta.respuesta = respuesta
        consulta.usuario_respuesta = autor
        consulta.fecha_respuesta = reloj.ahora()
        consulta.save(update_fields=["respuesta", "usuario_respuesta", "fecha_respuesta"])
        item.version += 1
        item.save(update_fields=["estado", "version"])
        registrar_cambio_de_item(item, estado_anterior, "responder", autor, respuesta)
        item.pedido = pedido
        recalcular_estado_del_pedido(pedido, autor, reloj.ahora())
        publicador.publicar(
            evento_de_item(
                "ConsultaRespondida",
                Accion.MODIFICAR,
                item,
                autor,
                hechos={"consulta_de_id": consulta.usuario_pregunta_id, "respuesta": respuesta},
                valores_anteriores={"nombre": item.descripcion, "estado": estado_anterior},
                valores_nuevos={
                    "nombre": item.descripcion,
                    "estado": item.estado,
                    "respuesta": respuesta,
                },
            )
        )
    return item
