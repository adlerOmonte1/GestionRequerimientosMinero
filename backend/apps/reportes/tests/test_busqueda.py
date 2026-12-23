"""CU-09.3 · Buscar y filtrar pedidos, despachos y órdenes (HU09, RF46).

Los filtros viven en los listados de cada app; aquí se prueban juntos sobre los mismos datos."""

import pytest

pytestmark = pytest.mark.django_db


def _codigos(respuesta) -> list[str]:
    assert respuesta.status_code == 200, respuesta.content
    return sorted(fila["codigo"] for fila in respuesta.data["results"])


@pytest.mark.parametrize(
    ("filtros", "esperados"),
    [
        ({"codigo": "00002"}, ["PED-2026-00002"]),
        ({"desde": "2026-12-11", "hasta": "2026-12-13"}, ["PED-2026-00003"]),
        ({"estado": "ENVIADO", "desde": "2026-12-01"}, ["PED-2026-00003"]),
        ({"descripcion": "TEFLON"}, ["PED-2026-00001"]),
        ({"vehiculo": "bkr-245"}, ["PED-2026-00001", "PED-2026-00002"]),
        ({"vehiculo": "bkr-245", "descripcion": "perno"}, ["PED-2026-00002"]),
    ],
)
def test_hu09_ca3_1_los_pedidos_cumplen_todos_los_filtros(
    api_como, mina, periodo_conocido, filtros, esperados
):
    """CA3.1: Se muestran solo los registros que cumplen todos los filtros."""
    respuesta = api_como(mina).get("/api/v1/pedidos/", filtros)

    assert _codigos(respuesta) == esperados


def test_hu09_ca3_1_por_solicitante_sin_importar_tildes(api_como, mina, periodo_conocido):
    """CA3.1: El filtro por solicitante compara nombres y apellidos."""
    solicitante = periodo_conocido.pedidos.urgente.usuario_solicitante
    solicitante.nombres = "Raúl"
    solicitante.save(update_fields=["nombres"])

    respuesta = api_como(mina).get("/api/v1/pedidos/", {"solicitante": "raul"})

    assert _codigos(respuesta) == ["PED-2026-00002"]


@pytest.mark.parametrize(
    ("filtros", "esperados"),
    [
        ({"buscar": "des-2026-00002"}, ["DES-2026-00002"]),
        ({"buscar": "teflon"}, ["DES-2026-00001"]),
        ({"buscar": "bkr245", "desde": "2026-12-12"}, ["DES-2026-00002"]),
        ({"vehiculo": "BKR", "hasta": "2026-12-11"}, ["DES-2026-00001"]),
        ({"descripcion": "arandela", "estado": "EN_TRANSITO"}, ["DES-2026-00002"]),
        ({"codigo": "00003"}, ["DES-2026-00003"]),
    ],
)
def test_hu09_ca3_1_los_despachos_cumplen_todos_los_filtros(
    api_como, mina, periodo_conocido, filtros, esperados
):
    """CA3.1: Código, fechas, estado, vehículo y lo que llevan."""
    respuesta = api_como(mina).get("/api/v1/despachos/", filtros)

    assert _codigos(respuesta) == esperados


@pytest.mark.parametrize(
    ("filtros", "esperados"),
    [
        ({"buscar": "man-2026-00002"}, ["MAN-2026-00002"]),
        ({"buscar": "hidrostal", "hasta": "2026-12-01"}, ["MAN-2026-00001"]),
        ({"descripcion": "ARRANCA", "desde": "2026-12-20"}, ["MAN-2026-00003"]),
        ({"codigo": "00001"}, ["MAN-2026-00001"]),
    ],
)
def test_hu09_ca3_1_las_ordenes_cumplen_todos_los_filtros(
    api_como, mina, periodo_conocido, filtros, esperados
):
    """CA3.1: Código, fechas, equipo y falla."""
    respuesta = api_como(mina).get("/api/v1/ordenes/", filtros)

    assert _codigos(respuesta) == esperados


def test_hu09_ca3_2_la_descripcion_no_distingue_mayusculas_ni_tildes(
    api_como, mina, periodo_conocido
):
    """CA3.2: «TEFLON» encuentra «Teflón»."""
    for texto in ("teflón", "TEFLON", "Tefl"):
        respuesta = api_como(mina).get("/api/v1/pedidos/", {"buscar": texto})
        assert _codigos(respuesta) == ["PED-2026-00001"]


def test_hu09_ca3_3_el_resultado_llega_paginado(api_como, mina, periodo_conocido):
    """CA3.3: Un resultado extenso se presenta paginado (RNF05)."""
    respuesta = api_como(mina).get("/api/v1/pedidos/", {"buscar": "PED"})

    assert respuesta.data["count"] == 4
    assert {"next", "previous", "results"} <= set(respuesta.data)
