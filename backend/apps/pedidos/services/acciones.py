"""Qué puede hacer cada usuario sobre un pedido y sus ítems · HU02 CU-02.5 a CU-02.7 y HU04.

Para que la pantalla muestre solo esos botones, con las mismas reglas que los servicios; el
permiso real lo vuelve a comprobar cada ruta."""

from apps.pedidos.models import Pedido, PedidoItem
from common.permisos import OFICINA, UNIDAD_MINERA, puede_anular_el_pedido

from .anulacion import ESTADOS_YA_DESPACHADOS
from .estados import ESTADOS_CON_RESPONSABLES, TRANSICIONES_DEL_ITEM, decisiones_posibles


def acciones_del_pedido(pedido: Pedido, usuario) -> dict:
    """CU-02.5 y CU-02.6. Ejemplo: su solicitante, con el pedido abierto y nada despachado →
    {'puede_agregar_items': True, 'puede_anular': True}."""
    es_solicitante = pedido.usuario_solicitante_id == usuario.pk
    abierto = pedido.estado not in (Pedido.CERRADO, Pedido.ANULADO)
    con_despachados = any(item.estado in ESTADOS_YA_DESPACHADOS for item in pedido.items.all())
    return {
        "puede_agregar_items": es_solicitante and abierto,
        "puede_anular": (
            puede_anular_el_pedido(usuario, pedido)
            and pedido.estado != Pedido.ANULADO
            and not con_despachados
        ),
    }


def _acciones_de_atencion(item: PedidoItem, usuario) -> dict:
    """HU04. Solo la oficina atiende. Ejemplo: un ítem POR_COMPRAR → puede asignar, marcar como
    comprado, revertir, postergar o no enviar."""
    es_oficina = usuario.tiene_rol(OFICINA)

    def admite(evento: str) -> bool:
        return es_oficina and (item.estado, evento) in TRANSICIONES_DEL_ITEM

    return {
        "decisiones": list(decisiones_posibles(item.estado)) if es_oficina else [],
        "puede_asignar": es_oficina and item.estado in ESTADOS_CON_RESPONSABLES,
        "puede_marcar_comprado": admite("marcar_comprado"),
        "puede_revertir": admite("revertir"),
        "puede_reevaluar": admite("reevaluar"),
    }


def acciones_del_item(item: PedidoItem, pedido: Pedido, usuario) -> dict:
    """CU-02.5 a CU-02.7 y HU04."""
    leido = bool(pedido.lecturas.all())
    con_consulta_abierta = any(consulta.respuesta is None for consulta in item.consultas.all())
    return {
        "puede_editar": (
            pedido.usuario_solicitante_id == usuario.pk
            and item.estado == PedidoItem.REGISTRADO
            and not leido
        ),
        "puede_anular": (
            puede_anular_el_pedido(usuario, pedido)
            and (item.estado, "anular") in TRANSICIONES_DEL_ITEM
        ),
        "puede_responder": (
            usuario.tiene_rol(UNIDAD_MINERA)
            and item.estado == PedidoItem.EN_CONSULTA
            and con_consulta_abierta
        ),
        **_acciones_de_atencion(item, usuario),
    }
