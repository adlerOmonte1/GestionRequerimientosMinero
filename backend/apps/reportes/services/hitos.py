"""Los momentos de un pedido que miden los indicadores · HU10 · CU-10.2.

Primera lectura, primera decisión y primera salida. El pedido llega con sus lecturas, su
historial y sus envíos ya leídos."""

from datetime import datetime, timedelta

from apps.despachos.models import Despacho
from apps.pedidos.models import Pedido
from apps.pedidos.services.estados import EVENTOS_DE_DECISION


def buscar_primera_lectura(pedido) -> datetime | None:
    """CU-10.2, I1: cuándo lo abrió la oficina por primera vez."""
    momentos = []
    for lectura in pedido.lecturas.all():
        momentos.append(lectura.fecha_hora)
    return min(momentos, default=None)


def buscar_primera_decision(pedido) -> datetime | None:
    """CU-10.2, I3: la primera vez que la oficina decidió sobre cualquiera de sus ítems."""
    momentos = []
    for item in pedido.items.all():
        for cambio in item.historial.all():
            if cambio.evento in EVENTOS_DE_DECISION:
                momentos.append(cambio.fecha_hora)
    return min(momentos, default=None)


def buscar_primera_salida(pedido) -> datetime | None:
    """CU-10.2, I2: la salida del primer despacho, sin anulados, que llevó algo de este pedido."""
    momentos = []
    for item in pedido.items.all():
        for linea in item.envios.all():
            if linea.despacho.estado != Despacho.ANULADO:
                momentos.append(linea.despacho.fecha_hora_salida)
    return min(momentos, default=None)


def decidio_a_tiempo(pedido, plazos: dict) -> bool:
    """CU-10.2, I3: la primera decisión llegó dentro del plazo de su tipo. `plazos` en minutos:
    {True (urgente): 30, False: 180}. Sin decisión, no está a tiempo."""
    decision = buscar_primera_decision(pedido)
    if decision is None:
        return False
    plazo = timedelta(minutes=plazos[pedido.tipo == Pedido.URGENTE])
    return decision - pedido.fecha_registro <= plazo


def medir_desde_el_envio(pedido, hito: datetime | None) -> timedelta | None:
    """CU-10.2: cuánto tardó en llegar a ese momento; `None` si aún no llegó."""
    if hito is None:
        return None
    return hito - pedido.fecha_registro
