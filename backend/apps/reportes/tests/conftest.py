"""Un periodo de prueba con resultados conocidos (HU10 CA2.3). Diciembre de 2026:

| Pedido | Tipo | Enviado | Leído | Primera decisión | Salió |
|---|---|---|---|---|---|
| P1 | Regular | 10/12 08:00 | +30 min | +60 min (a tiempo, plazo 180) | 11/12 08:00 (24 h) |
| P2 | Urgente | 10/12 10:00 | +10 min | +60 min (tarde, plazo 30) | 11/12 08:00 (22 h) |
| P3 | Regular | 12/12 10:00 | — | — | — |
| P0 | Regular | 20/11 (fuera del periodo) | | | |

Despachos: D1 (11/12, recibido: a conforme, b faltante, c conforme), D2 (13/12, en tránsito: d),
D3 (14/12, anulado). Órdenes: O1 2 días, O2 4 días y O3 sigue abierta.
"""

from datetime import UTC, datetime, timedelta
from types import SimpleNamespace

import pytest

from apps.despachos.models import Despacho, DespachoDetalle
from apps.despachos.tests.factories import (
    DespachoDetalleFactory,
    DespachoFactory,
    crear_linea_recibida,
)
from apps.mantenimiento.models import HistorialEstadoOrden, OrdenMantenimiento
from apps.mantenimiento.tests.factories import OrdenFactory
from apps.pedidos.models import HistorialEstadoItem, Pedido, PedidoItem, PedidoLectura
from apps.pedidos.tests.factories import PedidoFactory, PedidoItemFactory
from common.reloj import RelojFijo


def momento(dia: int, hora: int = 0, minuto: int = 0) -> datetime:
    """(10, 8) → 10/12/2026 08:00 UTC."""
    return datetime(2026, 12, dia, hora, minuto, tzinfo=UTC)


@pytest.fixture
def reloj_de_reportes():
    return RelojFijo(momento(22, 12))


def _crear_pedido(codigo, enviado, tipo=Pedido.REGULAR, estado=Pedido.ENVIADO):
    motivo = "Cargador parado" if tipo == Pedido.URGENTE else None  # el D07 lo exige
    return PedidoFactory(
        codigo=codigo, tipo=tipo, estado=estado, fecha_registro=enviado, motivo_urgencia=motivo
    )


def _leer(pedido, usuario, cuando):
    PedidoLectura.objects.create(pedido=pedido, usuario=usuario, fecha_hora=cuando)


def _decidir(item, usuario, cuando):
    HistorialEstadoItem.objects.create(
        pedido_item=item,
        estado_anterior=PedidoItem.REGISTRADO,
        estado_nuevo="EN_ALMACEN",
        evento="stock",
        usuario=usuario,
        fecha_hora=cuando,
    )


@pytest.fixture
def pedidos_del_periodo(oficina):
    primero = _crear_pedido("PED-2026-00001", momento(10, 8), estado=Pedido.RECIBIDO_CON_PENDIENTES)
    urgente = _crear_pedido(
        "PED-2026-00002", momento(10, 10), tipo=Pedido.URGENTE, estado=Pedido.DESPACHADO
    )
    sin_leer = _crear_pedido("PED-2026-00003", momento(12, 10))
    anterior = _crear_pedido("PED-2026-00004", datetime(2026, 11, 20, 8, 0, tzinfo=UTC))

    items = SimpleNamespace(
        a=PedidoItemFactory(pedido=primero, descripcion="Teflón"),
        b=PedidoItemFactory(pedido=primero, descripcion="Manguera"),
        c=PedidoItemFactory(pedido=urgente, descripcion="Perno"),
        d=PedidoItemFactory(pedido=urgente, descripcion="Arandela"),
    )
    _leer(primero, oficina, momento(10, 8, 30))
    _leer(urgente, oficina, momento(10, 10, 10))
    _decidir(items.a, oficina, momento(10, 9))
    _decidir(items.c, oficina, momento(10, 11))
    return SimpleNamespace(
        primero=primero, urgente=urgente, sin_leer=sin_leer, anterior=anterior, items=items
    )


@pytest.fixture
def despachos_del_periodo(pedidos_del_periodo, oficina, mina):
    items = pedidos_del_periodo.items
    recibido = DespachoFactory(
        codigo="DES-2026-00001",
        estado=Despacho.RECIBIDO,
        fecha_hora_salida=momento(11, 8),
        fecha_hora_llegada=momento(12, 8),
        usuario_registro=oficina,
        vehiculo__placa="BKR245",
    )
    crear_linea_recibida(recibido, items.a, DespachoDetalle.CONFORME, mina, momento(12, 9))
    crear_linea_recibida(recibido, items.b, DespachoDetalle.FALTANTE, mina, momento(12, 9))
    crear_linea_recibida(recibido, items.c, DespachoDetalle.CONFORME, mina, momento(12, 9))

    en_camino = DespachoFactory(
        codigo="DES-2026-00002",
        fecha_hora_salida=momento(13, 8),
        usuario_registro=oficina,
        vehiculo=recibido.vehiculo,
    )
    DespachoDetalleFactory(despacho=en_camino, pedido_item=items.d)

    anulado = DespachoFactory(
        codigo="DES-2026-00003",
        estado=Despacho.ANULADO,
        fecha_hora_salida=momento(14, 8),
        fecha_anulacion=momento(14, 9),
        motivo_anulacion="No salió",
        usuario_anulacion=oficina,
        usuario_registro=oficina,
    )
    DespachoDetalleFactory(despacho=anulado, pedido_item=items.d)
    return SimpleNamespace(recibido=recibido, en_camino=en_camino, anulado=anulado)


def _crear_orden(codigo, reportada, usuario, *, cerrada=None, pasos=()):
    orden = OrdenFactory(
        codigo=codigo,
        usuario_reporta=usuario,
        fecha_reporte=reportada,
        fecha_falla=reportada.date(),
        estado=OrdenMantenimiento.EN_OPERACION if cerrada else OrdenMantenimiento.REPORTADO,
        fecha_cierre=cerrada,
    )
    for estado, cuando in [(OrdenMantenimiento.REPORTADO, reportada), *pasos]:
        HistorialEstadoOrden.objects.create(
            orden_mantenimiento=orden,
            estado_nuevo=estado,
            evento="paso",
            usuario=usuario,
            usuario_responsable=usuario,
            fecha_hora=cuando,
        )
    return orden


@pytest.fixture
def ordenes_del_periodo(mina):
    un_dia = timedelta(days=1)
    corta = _crear_orden(
        "MAN-2026-00001",
        momento(1, 12),
        mina,
        cerrada=momento(3, 12),
        pasos=[
            (OrdenMantenimiento.EN_OFICINA, momento(1, 12) + un_dia),
            (OrdenMantenimiento.EN_OPERACION, momento(3, 12)),
        ],
    )
    larga = _crear_orden(
        "MAN-2026-00002",
        momento(5, 12),
        mina,
        cerrada=momento(9, 12),
        pasos=[(OrdenMantenimiento.EN_OPERACION, momento(9, 12))],
    )
    abierta = _crear_orden("MAN-2026-00003", momento(20, 12), mina)
    return SimpleNamespace(corta=corta, larga=larga, abierta=abierta)


@pytest.fixture
def periodo_conocido(pedidos_del_periodo, despachos_del_periodo, ordenes_del_periodo):
    return SimpleNamespace(
        pedidos=pedidos_del_periodo,
        despachos=despachos_del_periodo,
        ordenes=ordenes_del_periodo,
    )
