"""Códigos PED, DES y MAN (RN18, HT02 CA2 y CA3)."""

from datetime import UTC, datetime

import pytest

from common.correlativo import generar_codigo

pytestmark = pytest.mark.django_db


def test_hu02_ca1_1_cada_prefijo_lleva_su_propio_contador():
    """CA1.1. Dados códigos de distintos prefijos, cuando se piden, entonces cada uno avanza
    por su cuenta."""
    momento = datetime(2026, 12, 18, 15, 0, tzinfo=UTC)

    codigos = [generar_codigo(prefijo, momento) for prefijo in ("PED", "PED", "DES")]

    assert codigos == ["PED-2026-00001", "PED-2026-00002", "DES-2026-00001"]


def test_hu02_ca1_1_el_ano_es_el_de_lima():
    """CA1.1. Dado el 31/12 a las 23:30 en Lima (ya 1/1 en UTC), cuando se pide el código,
    entonces es del año que termina."""
    fin_de_ano_en_lima = datetime(2027, 1, 1, 4, 30, tzinfo=UTC)

    assert generar_codigo("PED", fin_de_ano_en_lima) == "PED-2026-00001"
