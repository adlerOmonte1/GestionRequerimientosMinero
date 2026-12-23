"""Anular un ítem o un pedido · HU02 · CU-02.6 · RF11, RN11, RN19, RN22.

Secuencia: docs/modulos/M02-registro-pedidos/diagramas/secuencia/CU-02.6-*

Anular no borra: queda visible con motivo, autor y fecha (CA6.6). Quién puede anular lo controla
el permiso de la vista (CA6.5).
"""

from django.db import transaction

from apps.pedidos.models import Pedido, PedidoItem
from apps.pedidos.repositories import ItemRepositorio, PedidoRepositorio
from common.eventos import Accion, PublicadorEventos, publicador_global
from common.excepciones import TransicionNoPermitida
from common.reloj import Reloj, reloj_del_sistema
from common.validadores import exigir_version

from .estado_pedido import recalcular_estado_del_pedido
from .estados import TRANSICIONES_DEL_ITEM, siguiente_estado_del_item
from .eventos import evento_de_item, evento_de_pedido, listar_ids_de_responsables
from .historial import registrar_cambio_de_item
from .validadores import exigir_motivo_de_anulacion

MENSAJE_YA_ANULADO = "El pedido ya está anulado."
MENSAJE_CON_DESPACHADOS = (
    "El pedido ya tiene ítems despachados: anule uno por uno los que siguen pendientes."
)
ESTADOS_YA_DESPACHADOS = ("DESPACHADO", "RECIBIDO", "RECIBIDO_CON_OBSERVACION", "FALTANTE")


def _marcar_anulado(item: PedidoItem, motivo: str, autor, momento) -> str:
    """Aplica la transición «anular» y devuelve el estado que tenía."""
    estado_anterior = item.estado
    item.estado = siguiente_estado_del_item(item.estado, "anular")
    item.motivo_anulacion = motivo
    item.fecha_anulacion = momento
    item.usuario_anulacion = autor
    item.version += 1
    item.save(
        update_fields=[
            "estado",
            "motivo_anulacion",
            "fecha_anulacion",
            "usuario_anulacion",
            "version",
        ]
    )
    registrar_cambio_de_item(item, estado_anterior, "anular", autor, motivo)
    return estado_anterior


def anular_item(
    item: PedidoItem,
    motivo: str,
    autor,
    *,
    version: int,
    publicador: PublicadorEventos = publicador_global,
    reloj: Reloj = reloj_del_sistema,
) -> PedidoItem:
    """CU-02.6 CA6.1 y CA6.2: cualquier ítem que aún no se despachó, con motivo."""
    motivo = exigir_motivo_de_anulacion(motivo)
    with transaction.atomic():
        pedido = PedidoRepositorio.bloquear(item.pedido_id)
        item = ItemRepositorio.bloquear(item.pk)
        exigir_version(item, version)
        estado_anterior = _marcar_anulado(item, motivo, autor, reloj.ahora())
        item.pedido = pedido
        recalcular_estado_del_pedido(pedido, autor, reloj.ahora())
        publicador.publicar(
            evento_de_item(
                "ItemAnulado",
                Accion.ANULAR,
                item,
                autor,
                hechos={"responsables_ids": listar_ids_de_responsables(item)},
                motivo=motivo,
                valores_anteriores={"nombre": item.descripcion, "estado": estado_anterior},
                valores_nuevos={"nombre": item.descripcion, "estado": item.estado},
            )
        )
    return item


def anular_pedido(
    pedido: Pedido,
    motivo: str,
    autor,
    *,
    version: int,
    publicador: PublicadorEventos = publicador_global,
    reloj: Reloj = reloj_del_sistema,
) -> Pedido:
    """CU-02.6 CA6.3 y CA6.4: el pedido completo solo si nada se despachó todavía."""
    motivo = exigir_motivo_de_anulacion(motivo)
    with transaction.atomic():
        pedido = PedidoRepositorio.bloquear(pedido.pk)
        exigir_version(pedido, version)
        if pedido.estado == Pedido.ANULADO:
            raise TransicionNoPermitida(MENSAJE_YA_ANULADO)
        estados = PedidoRepositorio.estados_de_los_items(pedido)
        if any(estado in ESTADOS_YA_DESPACHADOS for estado in estados):
            raise TransicionNoPermitida(MENSAJE_CON_DESPACHADOS)
        momento = reloj.ahora()
        responsables_ids = set()  # quienes tenían a cargo algún ítem que se anula (HU08 CA1.2)
        for item in pedido.items.select_for_update():
            if (item.estado, "anular") in TRANSICIONES_DEL_ITEM:
                responsables_ids.update(listar_ids_de_responsables(item))
                _marcar_anulado(item, motivo, autor, momento)
        estado_anterior = pedido.estado
        pedido.motivo_anulacion = motivo
        pedido.fecha_anulacion = momento
        pedido.usuario_anulacion = autor
        pedido.version += 1
        pedido.save(
            update_fields=["motivo_anulacion", "fecha_anulacion", "usuario_anulacion", "version"]
        )
        recalcular_estado_del_pedido(pedido, autor, momento)
        publicador.publicar(
            evento_de_pedido(
                "PedidoAnulado",
                Accion.ANULAR,
                pedido,
                autor,
                hechos={"responsables_ids": sorted(responsables_ids)},
                motivo=motivo,
                valores_anteriores={"estado": estado_anterior},
                valores_nuevos={"estado": pedido.estado},
            )
        )
    return pedido
