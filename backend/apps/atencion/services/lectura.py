"""Registrar quién leyó un pedido · HU03 · CU-03.2 · RF15, RN20.

Secuencia: docs/modulos/M03-atencion-oficina/diagramas/secuencia/CU-03.2-*
"""

from django.db import transaction

from apps.pedidos.models import Pedido, PedidoLectura
from apps.pedidos.repositories import PedidoRepositorio
from apps.pedidos.services.estado_pedido import recalcular_estado_del_pedido
from apps.pedidos.services.eventos import evento_de_pedido
from common.eventos import Accion, PublicadorEventos, publicador_global
from common.reloj import Reloj, reloj_del_sistema


def marcar_leido(
    pedido: Pedido,
    autor,
    *,
    publicador: PublicadorEventos = publicador_global,
    reloj: Reloj = reloj_del_sistema,
) -> Pedido:
    """HU03 CA2.1 y CA2.2 (CU-03.2): cada persona de la oficina queda una vez; la primera lectura
    deja el pedido LEIDO. La versión del pedido no cambia: leer no estorba a quien lo edita."""
    momento = reloj.ahora()
    with transaction.atomic():
        pedido = PedidoRepositorio.bloquear(pedido.pk)
        estado_anterior = pedido.estado
        PedidoLectura.objects.get_or_create(
            pedido=pedido, usuario=autor, defaults={"fecha_hora": momento}
        )
        recalcular_estado_del_pedido(pedido, autor, momento)
        if pedido.estado != estado_anterior:
            publicador.publicar(
                evento_de_pedido(
                    "PedidoLeido",
                    Accion.CAMBIAR_ESTADO,
                    pedido,
                    autor,
                    valores_anteriores={"estado": estado_anterior},
                    valores_nuevos={"estado": pedido.estado},
                )
            )
    return pedido
