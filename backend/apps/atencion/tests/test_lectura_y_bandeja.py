"""Lectura y bandeja de la oficina · HU03 · CU-03.1 y CU-03.2."""

from datetime import UTC, date, datetime

import pytest

from apps.atencion.repositories import BandejaRepositorio
from apps.atencion.services import lectura
from apps.pedidos.models import Pedido, PedidoItem, PedidoLectura
from apps.pedidos.tests.factories import ConsultaItemFactory, PedidoFactory, PedidoItemFactory

pytestmark = pytest.mark.django_db


@pytest.fixture
def leer(publicador, reloj):
    def _leer(pedido, usuario):
        return lectura.marcar_leido(pedido, usuario, publicador=publicador, reloj=reloj)

    return _leer


def pedido_con_item(**campos):
    pedido = PedidoFactory(**campos)
    PedidoItemFactory(pedido=pedido)
    return pedido


def test_hu03_ca2_1_abrir_un_pedido_enviado_lo_deja_leido(leer, oficina, reloj, eventos):
    """CA2.1. Dado un pedido ENVIADO, cuando la oficina lo abre, entonces pasa a LEIDO y queda
    quién y cuándo."""
    pedido = leer(pedido_con_item(), oficina)

    registro = PedidoLectura.objects.get()
    assert pedido.estado == Pedido.LEIDO
    assert (registro.usuario, registro.fecha_hora) == (oficina, reloj.ahora())
    assert [evento.nombre for evento in eventos] == ["PedidoLeido"]


def test_hu03_ca2_2_cada_lector_queda_registrado_una_vez(leer, oficina, luis, eventos):
    """CA2.2. Dado un pedido ya leído, cuando otro lo abre, entonces su lectura también queda."""
    pedido = pedido_con_item()
    leer(pedido, oficina)

    leer(pedido, luis)
    leer(pedido, luis)

    lectores = [registro.usuario for registro in PedidoLectura.objects.order_by("id")]
    assert lectores == [oficina, luis]
    assert len(eventos) == 1


def grupo(nombre):
    return list(getattr(BandejaRepositorio, nombre)())


def test_hu03_ca1_1_agrupa_los_pendientes_por_tipo(luis):
    """CA1.1. Dados pedidos sin leer e ítems sin decisión, cuando se abre la bandeja, entonces se
    ven agrupados por tipo."""
    sin_leer = pedido_con_item()
    respondida = ConsultaItemFactory(
        pedido_item__estado=PedidoItem.REGISTRADO,
        respuesta="Clase 10",
        usuario_respuesta=luis,
        fecha_respuesta=datetime(2026, 12, 18, tzinfo=UTC),
    ).pedido_item
    esperando = ConsultaItemFactory().pedido_item
    vencido = PedidoItemFactory(
        motivo_postergacion="Llega el lunes", fecha_prevista=date(2026, 12, 18)
    )
    faltante = PedidoItemFactory(estado=PedidoItem.FALTANTE)

    assert sin_leer in grupo("pedidos_sin_leer")
    assert grupo("items_sin_decision") == [sin_leer.items.get()]
    assert grupo("consultas_respondidas") == [respondida]
    assert grupo("en_consulta") == [esperando]
    assert grupo("postergados_vencidos") == [vencido]
    assert grupo("faltantes") == [faltante]


def test_hu03_ca1_2_lo_urgente_va_primero_y_luego_lo_mas_antiguo():
    """CA1.2. Dado un pedido urgente, cuando aparece en la bandeja, entonces va primero."""
    antiguo = pedido_con_item()
    reciente = pedido_con_item()
    urgente = pedido_con_item(tipo=Pedido.URGENTE, motivo_urgencia="Máquina detenida")

    assert grupo("pedidos_sin_leer") == [urgente, antiguo, reciente]


def test_hu03_ca1_3_un_pedido_leido_sale_de_sin_leer_y_sus_items_siguen(leer, oficina):
    """CA1.3. Dado un pedido leído, cuando otro abre la bandeja, entonces ya no figura sin leer y
    sus ítems siguen pendientes."""
    pedido = pedido_con_item()

    leer(pedido, oficina)

    assert grupo("pedidos_sin_leer") == []
    assert grupo("items_sin_decision") == [pedido.items.get()]
