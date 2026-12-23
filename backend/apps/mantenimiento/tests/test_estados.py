import pytest

from apps.mantenimiento.services.estados import (
    TRANSICIONES_DE_LA_ORDEN,
    siguiente_estado_de_la_orden,
)
from common.excepciones import TransicionNoPermitida

ESTADOS = (
    "REPORTADO",
    "EN_TRASLADO_A_OFICINA",
    "EN_OFICINA",
    "EN_TALLER",
    "EN_ALMACEN",
    "EN_TRASLADO_A_MINA",
    "EN_OPERACION",
    "DADO_DE_BAJA",
)
EVENTOS = sorted({evento for _, evento in TRANSICIONES_DE_LA_ORDEN})


@pytest.mark.parametrize(("estado", "evento"), sorted(TRANSICIONES_DE_LA_ORDEN))
def test_hu07_ca2_1_cada_transicion_del_d03_se_permite(estado, evento):
    """CA2.1: un evento permitido cambia el estado."""
    destino = TRANSICIONES_DE_LA_ORDEN[(estado, evento)]

    assert siguiente_estado_de_la_orden(estado, evento) == destino


def _listar_pares_prohibidos() -> list[tuple[str, str]]:
    """Todas las combinaciones de estado y evento que el D03 §8.2 no dibuja."""
    prohibidos = []
    for estado in ESTADOS:
        for evento in EVENTOS:
            if (estado, evento) not in TRANSICIONES_DE_LA_ORDEN:
                prohibidos.append((estado, evento))
    return prohibidos


@pytest.mark.parametrize(("estado", "evento"), _listar_pares_prohibidos())
def test_hu07_ca2_2_todo_lo_demas_se_rechaza(estado, evento):
    """CA2.2: una transición que no está en el D03 §8.2 se rechaza."""
    with pytest.raises(TransicionNoPermitida):
        siguiente_estado_de_la_orden(estado, evento)
