"""CU-10.2 · Calcular los indicadores de seguimiento (HU10, RF52)."""

from datetime import date

import pytest

from apps.reportes.services.indicadores import calcular_indicadores

pytestmark = pytest.mark.django_db

DICIEMBRE = (date(2026, 12, 1), date(2026, 12, 31))


def _valores(resultado) -> dict:
    """{'I1': 1200, 'I3': 33.3, …}."""
    valores = {}
    for indicador in resultado["indicadores"]:
        valores[indicador["codigo"]] = indicador["valor"]
    return valores


def test_hu10_ca2_1_cada_indicador_usa_la_formula_del_d02(periodo_conocido, reloj_de_reportes):
    """CA2.1: Dados datos en un periodo, cuando se consultan los indicadores, entonces se calculan
    con la fórmula del D02 para ese periodo."""
    resultado = calcular_indicadores(*DICIEMBRE, reloj=reloj_de_reportes)

    assert [indicador["codigo"] for indicador in resultado["indicadores"]] == [
        "I1",
        "I2",
        "I3",
        "I4",
        "I5",
        "I6",
        "I7",
    ]
    assert resultado["pedidos_enviados"] == 3


def test_hu10_ca2_2_sin_datos_no_es_cero(reloj_de_reportes):
    """CA2.2: Dado un indicador sin datos en el periodo, entonces es «sin datos» y no cero."""
    resultado = calcular_indicadores(*DICIEMBRE, reloj=reloj_de_reportes)

    assert set(_valores(resultado).values()) == {None}
    assert resultado["pedidos_enviados"] == 0


def test_hu10_ca2_3_coincide_con_el_calculo_manual(periodo_conocido, reloj_de_reportes):
    """CA2.3: Dado un conjunto de datos con resultados conocidos, los indicadores coinciden."""
    valores = _valores(calcular_indicadores(*DICIEMBRE, reloj=reloj_de_reportes))

    assert valores == {
        "I1": 20 * 60,  # (30 + 10) / 2 minutos
        "I2": 23 * 3600,  # (24 + 22) / 2 horas
        "I3": 33.3,  # 1 de 3 pedidos con la decisión dentro de su plazo
        "I4": 50.0,  # 2 conformes de 4 ítems despachados
        "I5": 25.0,  # 1 faltante de 4
        "I6": 50.0,  # 1 recibido de 2 despachos
        "I7": 3 * 86400,  # (2 + 4) / 2 días; la orden abierta no cuenta
    }


def test_hu10_ca2_3_por_tipo_por_estado_y_por_etapa(periodo_conocido, reloj_de_reportes):
    """CA2.3: Las tablas de la W27 salen de los mismos datos."""
    resultado = calcular_indicadores(*DICIEMBRE, reloj=reloj_de_reportes)

    por_tipo = {fila["tipo"]: fila for fila in resultado["pedidos_por_tipo"]}
    assert por_tipo["URGENTE"] == {
        "tipo": "URGENTE",
        "pedidos": 1,
        "lectura": 10 * 60,
        "atencion": 22 * 3600,
        "faltantes": 0.0,
    }
    assert por_tipo["SEMANAL_VIVERES"]["lectura"] is None

    por_estado = {fila["estado"]: fila["cantidad"] for fila in resultado["pedidos_por_estado"]}
    assert por_estado["ENVIADO"] == 1
    assert por_estado["DESPACHADO"] == 1
    assert por_estado["ANULADO"] == 0

    etapas = {fila["etapa"]: fila["duracion"] for fila in resultado["mantenimiento_por_etapa"]}
    assert etapas["ESPERA_EN_MINA"] == 216000  # (1 + 4) / 2 días
    assert etapas["ESPERA_EN_OFICINA"] == 86400
    assert etapas["TALLER"] is None
