"""CU-10.1 · Emitir reportes de gestión (HU10, RF51)."""

from datetime import date

import pytest

from apps.reportes.services.reportes import TIPOS_DE_REPORTE, generar_reporte
from common.excepciones import ValidacionNegocio

pytestmark = pytest.mark.django_db

DICIEMBRE = (date(2026, 12, 1), date(2026, 12, 31))


def test_hu10_ca1_1_pedidos_por_estado_con_totales(periodo_conocido, reloj_de_reportes):
    """CA1.1: Dado un rango, cuando se genera un reporte, entonces hay tablas con totales."""
    reporte = generar_reporte("pedidos-por-estado", *DICIEMBRE, reloj=reloj_de_reportes)

    assert reporte.filas == [
        {"estado": "Enviado", "pedidos": 1},
        {"estado": "Despachado", "pedidos": 1},
        {"estado": "Recibido con pendientes", "pedidos": 1},
    ]
    assert reporte.totales == {"estado": "Total", "pedidos": 3}


def test_hu10_ca1_1_tiempos_de_lectura_y_atencion(periodo_conocido, reloj_de_reportes):
    """CA1.1: Una fila por pedido y el promedio al final."""
    reporte = generar_reporte("tiempos-de-lectura-y-atencion", *DICIEMBRE, reloj=reloj_de_reportes)

    codigos = [fila["codigo"] for fila in reporte.filas]
    assert codigos == ["PED-2026-00001", "PED-2026-00002", "PED-2026-00003"]
    assert reporte.filas[0]["lectura"] == 30 * 60
    assert reporte.filas[2]["atencion"] is None
    assert reporte.totales["lectura"] == 20 * 60
    assert reporte.totales["atencion"] == 23 * 3600


def test_hu10_ca1_1_faltantes_por_despacho(periodo_conocido, reloj_de_reportes):
    """CA1.1: Sin los anulados, con ítems, faltantes y porcentaje."""
    reporte = generar_reporte("faltantes-por-despacho", *DICIEMBRE, reloj=reloj_de_reportes)

    assert [fila["codigo"] for fila in reporte.filas] == ["DES-2026-00001", "DES-2026-00002"]
    assert reporte.filas[0]["items"] == 3
    assert reporte.filas[0]["faltantes"] == 1
    assert reporte.filas[0]["porcentaje"] == 33.3
    assert reporte.totales["items"] == 4
    assert reporte.totales["porcentaje"] == 25.0


def test_hu10_ca1_1_despachos_por_vehiculo(periodo_conocido, reloj_de_reportes):
    """CA1.1: Los viajes de cada vehículo en el rango, por sentido."""
    reporte = generar_reporte("despachos-por-vehiculo", *DICIEMBRE, reloj=reloj_de_reportes)

    assert reporte.filas == [{"placa": "BKR245", "hacia_mina": 2, "hacia_oficina": 0, "total": 2}]
    assert reporte.totales == {"placa": "Total", "hacia_mina": 2, "hacia_oficina": 0, "total": 2}


def test_hu10_ca1_1_tiempos_de_mantenimiento(periodo_conocido, reloj_de_reportes):
    """CA1.1: Cada orden con sus etapas; el promedio es de las cerradas."""
    reporte = generar_reporte("tiempos-de-mantenimiento", *DICIEMBRE, reloj=reloj_de_reportes)

    assert [fila["codigo"] for fila in reporte.filas] == [
        "MAN-2026-00001",
        "MAN-2026-00002",
        "MAN-2026-00003",
    ]
    assert reporte.filas[0]["ESPERA_EN_OFICINA"] == 86400
    assert reporte.filas[2]["total"] == 2 * 86400  # abierta: hasta ahora
    assert reporte.totales["total"] == 3 * 86400


@pytest.mark.parametrize("tipo", TIPOS_DE_REPORTE)
def test_hu10_ca1_2_un_rango_sin_datos_no_es_un_error(tipo, reloj_de_reportes):
    """CA1.2: Dado un rango sin datos, entonces el sistema lo indica sin error."""
    reporte = generar_reporte(tipo, *DICIEMBRE, reloj=reloj_de_reportes)

    assert reporte.filas == []
    assert reporte.totales is None


def test_hu10_ca1_3_el_inicio_no_puede_ser_posterior_al_fin(reloj_de_reportes):
    """CA1.3: Dado un rango cuyo inicio es posterior al fin, entonces se rechaza."""
    with pytest.raises(ValidacionNegocio):
        generar_reporte(
            "pedidos-por-estado", date(2026, 12, 2), date(2026, 12, 1), reloj=reloj_de_reportes
        )
