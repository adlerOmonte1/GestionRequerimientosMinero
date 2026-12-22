from decimal import Decimal

import pytest

from apps.pedidos.models import PedidoItem
from apps.pedidos.tests.factories import PedidoItemFactory

from .factories import AsignacionItemFactory, ColaboradorFactory


@pytest.fixture
def luis(db):
    return ColaboradorFactory(username="luis", nombres="Luis", apellidos="Huamán")


@pytest.fixture
def fran(db):
    return ColaboradorFactory(username="fran", nombres="Fran", apellidos="Soto")


@pytest.fixture
def item(db):
    return PedidoItemFactory(descripcion='Tubo PVC 2"', cantidad=Decimal("10"))


@pytest.fixture
def item_por_comprar(luis):
    item = PedidoItemFactory(descripcion="Cemento", estado=PedidoItem.POR_COMPRAR)
    AsignacionItemFactory(pedido_item=item, usuario_asignado=luis)
    return item
