"""Estados del ítem (D03 §8.1) y estado calculado del pedido (D03 §8.3, RN02)."""

import pytest

from apps.pedidos.services.estado_pedido import calcular_estado_del_pedido
from apps.pedidos.services.estados import TRANSICIONES_DEL_ITEM, siguiente_estado_del_item
from common.excepciones import TransicionNoPermitida

TRANSICIONES_DEL_D03 = [
    ("REGISTRADO", "consultar", "EN_CONSULTA"),
    ("EN_CONSULTA", "responder", "REGISTRADO"),
    ("REGISTRADO", "comprar", "POR_COMPRAR"),
    ("REGISTRADO", "stock", "EN_ALMACEN"),
    ("REGISTRADO", "postergar", "POSTERGADO"),
    ("REGISTRADO", "no_enviar", "NO_ENVIADO"),
    ("POSTERGADO", "llegar_fecha", "REGISTRADO"),
    ("NO_ENVIADO", "reevaluar", "REGISTRADO"),
    ("POR_COMPRAR", "marcar_comprado", "EN_ALMACEN"),
    ("POR_COMPRAR", "postergar", "POSTERGADO"),
    ("POR_COMPRAR", "no_enviar", "NO_ENVIADO"),
    ("POR_COMPRAR", "revertir", "REGISTRADO"),
    ("EN_ALMACEN", "revertir", "REGISTRADO"),
    ("POSTERGADO", "revertir", "REGISTRADO"),
    ("EN_ALMACEN", "despachar", "DESPACHADO"),
    ("DESPACHADO", "anular_despacho", "EN_ALMACEN"),
    ("DESPACHADO", "recibir", "RECIBIDO"),
    ("DESPACHADO", "observar", "RECIBIDO_CON_OBSERVACION"),
    ("DESPACHADO", "faltar", "FALTANTE"),
    ("FALTANTE", "decidir_de_nuevo", "REGISTRADO"),
    ("REGISTRADO", "anular", "ANULADO"),
    ("EN_CONSULTA", "anular", "ANULADO"),
    ("POR_COMPRAR", "anular", "ANULADO"),
    ("EN_ALMACEN", "anular", "ANULADO"),
    ("POSTERGADO", "anular", "ANULADO"),
    ("FALTANTE", "anular", "ANULADO"),
]


@pytest.mark.parametrize(("origen", "evento", "destino"), TRANSICIONES_DEL_D03)
def test_hu02_ca6_1_cada_transicion_del_d03_esta_permitida(origen, evento, destino):
    """HU02 CA6.1 · Dado el estado y el evento del D03 §8.1, cuando se aplica, entonces el ítem
    pasa al estado que dice la tabla."""
    assert siguiente_estado_del_item(origen, evento) == destino


def test_hu02_ca6_1_la_tabla_no_tiene_transiciones_de_mas():
    """HU02 CA6.1 · Dada la tabla del programa, cuando se compara con el D03, entonces no sobra
    ninguna."""
    esperadas = {(origen, evento) for origen, evento, _destino in TRANSICIONES_DEL_D03}

    assert set(TRANSICIONES_DEL_ITEM) == esperadas


@pytest.mark.parametrize(
    "estado", ["DESPACHADO", "RECIBIDO", "RECIBIDO_CON_OBSERVACION", "NO_ENVIADO", "ANULADO"]
)
def test_hu02_ca6_2_no_se_anula_un_item_despachado_o_terminado(estado):
    """HU02 CA6.2 · Dado un ítem despachado o en estado final, cuando se intenta anular, entonces
    el sistema no lo permite."""
    with pytest.raises(TransicionNoPermitida):
        siguiente_estado_del_item(estado, "anular")


@pytest.mark.parametrize(
    ("anulado", "estados", "hay_recepciones", "leido", "esperado"),
    [
        (True, ["REGISTRADO"], False, False, "ANULADO"),
        (False, ["ANULADO", "ANULADO"], False, True, "ANULADO"),
        (False, ["RECIBIDO", "NO_ENVIADO", "ANULADO"], True, True, "CERRADO"),
        (False, ["RECIBIDO", "REGISTRADO"], True, True, "RECIBIDO_CON_PENDIENTES"),
        (False, ["DESPACHADO", "DESPACHADO"], False, True, "DESPACHADO"),
        (False, ["DESPACHADO", "EN_ALMACEN"], False, True, "DESPACHO_PARCIAL"),
        (False, ["POR_COMPRAR", "REGISTRADO"], False, False, "EN_ATENCION"),
        (False, ["REGISTRADO"], False, True, "LEIDO"),
        (False, ["REGISTRADO", "ANULADO"], False, False, "ENVIADO"),
    ],
)
def test_hu02_ca8_2_el_estado_del_pedido_sale_de_sus_items(
    anulado, estados, hay_recepciones, leido, esperado
):
    """HU02 CA8.2 · Dados los ítems y lecturas de un pedido, cuando se calcula su estado, entonces
    sale el primero de la tabla del D03 §8.3 cuya condición se cumple (RN02)."""
    calculado = calcular_estado_del_pedido(
        anulado=anulado,
        estados_de_items=estados,
        hay_recepciones=hay_recepciones,
        leido=leido,
    )

    assert calculado == esperado
