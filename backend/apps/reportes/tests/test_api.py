"""CU-10.1 a CU-10.3 por la API: perfiles, respuestas y archivos de Excel."""

from datetime import date, datetime
from io import BytesIO

import pytest
from openpyxl import load_workbook

from apps.pedidos.tests.factories import PedidoFactory, PedidoItemFactory

pytestmark = pytest.mark.django_db

XLSX = "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
DICIEMBRE = {"desde": "2026-12-01", "hasta": "2026-12-31"}


def _abrir_hoja(respuesta):
    assert respuesta.status_code == 200, respuesta.content
    assert respuesta["Content-Type"] == XLSX
    assert "attachment" in respuesta["Content-Disposition"]
    return load_workbook(BytesIO(respuesta.content)).active


def _filas(hoja) -> list[tuple]:
    return list(hoja.iter_rows(values_only=True))


def test_hu10_ca1_1_el_administrador_genera_un_reporte(api_como, administrador, periodo_conocido):
    """CA1.1: Con un rango, la API devuelve columnas, filas y totales."""
    respuesta = api_como(administrador).get("/api/v1/reportes/pedidos-por-estado/", DICIEMBRE)

    assert respuesta.status_code == 200
    assert respuesta.data["columnas"][0] == {"clave": "estado", "titulo": "Estado", "tipo": "texto"}
    assert respuesta.data["totales"]["pedidos"] == 3


def test_hu10_ca1_3_un_rango_al_reves_es_un_400(api_como, administrador):
    """CA1.3: El sistema rechaza el rango."""
    respuesta = api_como(administrador).get(
        "/api/v1/reportes/pedidos-por-estado/", {"desde": "2026-12-02", "hasta": "2026-12-01"}
    )

    assert respuesta.status_code == 400
    assert respuesta.data["campo"] == "desde"


def test_hu10_ca1_1_un_reporte_que_no_existe_es_un_404(api_como, administrador):
    """CA1.1: Solo existen los cinco reportes del RF51."""
    respuesta = api_como(administrador).get("/api/v1/reportes/otro/")

    assert respuesta.status_code == 404


@pytest.mark.parametrize(
    "camino", ["/api/v1/reportes/indicadores/", "/api/v1/reportes/pedidos-por-estado/"]
)
def test_hu10_ca1_1_solo_el_administrador_ve_los_reportes(api_como, oficina, mina, api, camino):
    """CA1.1 (RNF11): Los reportes son del Administrador."""
    assert api.get(camino).status_code == 401
    assert api_como(oficina).get(camino).status_code == 403
    assert api_como(mina).get(camino).status_code == 403


def test_hu10_ca2_1_la_api_entrega_los_indicadores(api_como, administrador, periodo_conocido):
    """CA2.1: Los siete indicadores del periodo."""
    respuesta = api_como(administrador).get("/api/v1/reportes/indicadores/", DICIEMBRE)

    assert respuesta.status_code == 200
    assert len(respuesta.data["indicadores"]) == 7
    assert respuesta.data["indicadores"][0]["valor"] == 1200


def test_hu10_ca3_1_el_reporte_se_exporta_con_los_mismos_datos(
    api_como, administrador, periodo_conocido
):
    """CA3.1: Se descarga un .xlsx con los mismos datos, filtros y encabezados."""
    respuesta = api_como(administrador).get(
        "/api/v1/reportes/pedidos-por-estado/", {**DICIEMBRE, "formato": "xlsx"}
    )

    filas = _filas(_abrir_hoja(respuesta))
    assert filas[0] == ("Estado", "Pedidos")
    assert filas[-1] == ("Total", 3)
    assert "2026-12-01_2026-12-31" in respuesta["Content-Disposition"]


def test_hu10_ca3_1_los_indicadores_tambien_se_exportan(api_como, administrador, periodo_conocido):
    """CA3.1: El botón de la W27 descarga los siete indicadores."""
    respuesta = api_como(administrador).get(
        "/api/v1/reportes/indicadores/", {**DICIEMBRE, "formato": "xlsx"}
    )

    filas = _filas(_abrir_hoja(respuesta))
    assert len(filas) == 8
    assert filas[1][0] == "I1"


def test_hu10_ca3_2_las_fechas_y_cantidades_no_se_vuelven_texto(
    api_como, administrador, periodo_conocido
):
    """CA3.2: Dados datos con fechas y cantidades, entonces se conservan como tales."""
    respuesta = api_como(administrador).get(
        "/api/v1/reportes/tiempos-de-lectura-y-atencion/", {**DICIEMBRE, "formato": "xlsx"}
    )

    primera = _filas(_abrir_hoja(respuesta))[1]
    assert primera[2] == datetime(2026, 12, 10, 3, 0)  # hora de Lima
    assert primera[5] == 0.5  # horas


def test_hu10_ca3_3_sin_registros_solo_van_los_encabezados(api_como, administrador):
    """CA3.3: Dado un resultado sin registros, el archivo contiene solo los encabezados."""
    respuesta = api_como(administrador).get(
        "/api/v1/reportes/despachos-por-vehiculo/", {"formato": "xlsx"}
    )

    assert _filas(_abrir_hoja(respuesta)) == [
        ("Placa", "Hacia la mina", "Hacia la oficina", "Total")
    ]


def test_hu10_ca3_1_la_busqueda_de_pedidos_se_exporta_filtrada(api_como, administrador):
    """CA3.1: La búsqueda exportada trae lo mismo que la pantalla."""
    PedidoItemFactory(pedido=PedidoFactory(codigo="PED-2026-00001"), descripcion="Perno")
    PedidoItemFactory(pedido=PedidoFactory(codigo="PED-2026-00002"), descripcion="Manguera")

    respuesta = api_como(administrador).get(
        "/api/v1/pedidos/", {"buscar": "perno", "formato": "xlsx"}
    )

    filas = _filas(_abrir_hoja(respuesta))
    assert [fila[0] for fila in filas] == ["Código", "PED-2026-00001"]
    assert filas[1][5].date() == date(2026, 12, 19)  # la fecha en que se necesita


def test_hu10_ca3_1_un_texto_que_parece_formula_queda_como_texto(api_como, administrador):
    """CA3.1: El archivo trae el mismo texto que la pantalla, sin ejecutarlo."""
    PedidoItemFactory(descripcion="=1+1")

    respuesta = api_como(administrador).get("/api/v1/pedidos/", {"formato": "xlsx"})

    celda = _abrir_hoja(respuesta)["H2"]
    assert celda.value == "=1+1"
    assert celda.data_type == "s"


@pytest.mark.parametrize("camino", ["/api/v1/pedidos/", "/api/v1/despachos/", "/api/v1/ordenes/"])
def test_hu10_ca3_1_solo_el_administrador_exporta_las_busquedas(
    api_como, oficina, mina, administrador, camino
):
    """CA3.1 (RNF11): Los demás buscan, pero no exportan."""
    assert api_como(oficina).get(camino, {"formato": "xlsx"}).status_code == 403
    assert api_como(mina).get(camino, {"formato": "xlsx"}).status_code == 403
    assert api_como(oficina).get(camino).status_code == 200
    _abrir_hoja(api_como(administrador).get(camino, {"formato": "xlsx"}))
