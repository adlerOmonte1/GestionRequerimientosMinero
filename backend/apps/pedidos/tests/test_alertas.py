"""Qué pedidos se alertan por plazo · HU08 · CU-08.3 (CA3.1 a CA3.4). Que no se repita (CA3.5) lo
prueba `notificaciones`, que guarda el aviso."""

from datetime import timedelta
from io import StringIO

import pytest
from django.core.management import call_command
from django.utils import timezone

from apps.pedidos.models import Pedido, PedidoItem
from apps.pedidos.services.alertas import alertar_pedidos_atrasados
from common.reloj import RelojFijo

from .factories import PedidoFactory, PedidoItemFactory

pytestmark = pytest.mark.django_db


def reloj_pasados(minutos: int) -> RelojFijo:
    return RelojFijo(timezone.now() + timedelta(minutes=minutos))


def crear_pedido(estado: str = Pedido.ENVIADO, **campos) -> Pedido:
    pedido = PedidoFactory(estado=estado, **campos)
    PedidoItemFactory(pedido=pedido)
    return pedido


def listar_alertados(eventos) -> list[tuple]:
    return [(evento.codigo_entidad, evento.para_avisar["condicion"]) for evento in eventos]


def test_hu08_ca3_1_un_enviado_sin_leer_fuera_de_plazo_se_alerta(publicador, eventos):
    """CA3.1. Dado un pedido ENVIADO que supera sin ser leído el plazo de su tipo, entonces se
    alerta."""
    pedido = crear_pedido()

    alertar_pedidos_atrasados(publicador=publicador, reloj=reloj_pasados(181))

    assert listar_alertados(eventos) == [(pedido.codigo, "SIN_LEER")]
    assert eventos[0].se_audita is False


def test_hu08_ca3_1_dentro_del_plazo_no_se_alerta(publicador, eventos):
    """CA3.1. Antes de cumplirse el plazo no hay alerta."""
    crear_pedido()

    alertar_pedidos_atrasados(publicador=publicador, reloj=reloj_pasados(179))

    assert eventos == []


def test_hu08_ca3_2_un_leido_con_items_sin_decision_dice_cuantos(publicador, eventos):
    """CA3.2. Dado un pedido leído con ítems sin decisión al cumplirse el plazo, entonces se alerta
    indicando cuántos."""
    pedido = crear_pedido(Pedido.EN_ATENCION)
    PedidoItemFactory(pedido=pedido)
    PedidoItemFactory(pedido=pedido, estado=PedidoItem.POR_COMPRAR)

    alertar_pedidos_atrasados(publicador=publicador, reloj=reloj_pasados(181))

    assert listar_alertados(eventos) == [(pedido.codigo, "SIN_DECISION")]
    assert eventos[0].para_avisar["items_sin_decidir"] == 2


def test_hu08_ca3_3_el_urgente_usa_su_plazo_mas_corto(publicador, eventos):
    """CA3.3. Dado un pedido urgente, entonces se aplica el plazo de los urgentes."""
    urgente = crear_pedido(tipo=Pedido.URGENTE, motivo_urgencia="Bomba detenida")
    crear_pedido()

    alertar_pedidos_atrasados(publicador=publicador, reloj=reloj_pasados(31))

    assert listar_alertados(eventos) == [(urgente.codigo, "SIN_LEER")]
    assert eventos[0].para_avisar["plazo_en_minutos"] == 30


def test_hu08_ca3_4_un_leido_con_todo_decidido_no_se_alerta(publicador, eventos):
    """CA3.4. Dado un pedido leído y con todos sus ítems decididos, entonces no hay alerta."""
    pedido = PedidoFactory(estado=Pedido.EN_ATENCION)
    PedidoItemFactory(pedido=pedido, estado=PedidoItem.POR_COMPRAR)

    alertar_pedidos_atrasados(publicador=publicador, reloj=reloj_pasados(600))

    assert eventos == []


def test_hu08_ca3_1_el_comando_dice_cuantos_estan_fuera_de_plazo():
    """CA3.1. El cron muestra cuántos pedidos están fuera de plazo."""
    crear_pedido()
    salida = StringIO()

    call_command("alertas_por_plazo", stdout=salida)

    assert salida.getvalue() == "Pedidos fuera de plazo: 0\n"
