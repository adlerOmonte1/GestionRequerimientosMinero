import pytest

from apps.despachos.services.estados import siguiente_estado_del_despacho
from common.excepciones import TransicionNoPermitida


@pytest.mark.parametrize(
    ("estado", "evento", "destino"),
    [("EN_TRANSITO", "completar", "RECIBIDO"), ("EN_TRANSITO", "anular", "ANULADO")],
)
def test_hu05_ca5_1_transiciones_permitidas_del_despacho(estado, evento, destino):
    """CA5.1 · D03 §8.4: un despacho en tránsito se recibe o se anula."""
    assert siguiente_estado_del_despacho(estado, evento) == destino


@pytest.mark.parametrize(
    ("estado", "evento"),
    [
        ("RECIBIDO", "anular"),
        ("RECIBIDO", "completar"),
        ("ANULADO", "anular"),
        ("ANULADO", "completar"),
    ],
)
def test_hu05_ca5_2_lo_que_no_admite_el_d03_responde_409(estado, evento):
    """CA5.2: recibido o anulado ya no cambian."""
    with pytest.raises(TransicionNoPermitida):
        siguiente_estado_del_despacho(estado, evento)
