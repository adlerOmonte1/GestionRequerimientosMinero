"""La API de los despachos: éxito, 400, 403 y 409 (los criterios completos se prueban en los
servicios)."""

import pytest

from apps.catalogos.tests.factories import VehiculoFactory

from .conftest import SALIDA

RUTA = "/api/v1/despachos/"


@pytest.fixture
def cuerpo(vehiculo, item):
    return {
        "sentido": "HACIA_MINA",
        "vehiculo": vehiculo.pk,
        "fecha_hora_salida": SALIDA.isoformat(),
        "numero_bultos": 2,
        "items": [{"pedido_item_id": item.pk, "cantidad_enviada": "6"}],
    }


@pytest.fixture
def registrado(api_como, oficina, cuerpo):
    return api_como(oficina).post(RUTA, cuerpo, format="json").json()


def test_hu05_ca2_1_la_oficina_registra_y_recibe_el_detalle(api_como, oficina, cuerpo):
    """CA2.1: 201 con el código y las líneas."""
    respuesta = api_como(oficina).post(RUTA, cuerpo, format="json")

    assert respuesta.status_code == 201
    despacho = respuesta.json()
    assert despacho["codigo"].startswith("DES-")
    assert despacho["conductor"] == "Marco Espinoza"
    assert despacho["lineas"][0]["cantidad_disponible"] == "10.000"
    assert despacho["acciones"] == ["confirmar_salida", "anular"]


def test_hu05_ca2_4_una_cantidad_de_mas_responde_400(api_como, oficina, cuerpo):
    """CA2.4."""
    cuerpo["items"][0]["cantidad_enviada"] = "11"

    respuesta = api_como(oficina).post(RUTA, cuerpo, format="json")

    assert respuesta.status_code == 400
    assert respuesta.json()["campo"] == "items"


def test_hu05_ca2_6_el_administrador_no_registra_despachos(api_como, administrador, cuerpo):
    """RNF11: 403."""
    respuesta = api_como(administrador).post(RUTA, cuerpo, format="json")

    assert respuesta.status_code == 403


def test_hu05_ca2_1_sin_sesion_responde_401(api):
    """RNF11."""
    assert api.get(RUTA).status_code == 401


def test_hu05_ca1_5_la_unidad_minera_ve_el_nombre_y_no_el_dni_ni_el_telefono(
    api_como, mina, registrado
):
    """CA1.5 (RNF13): en el despacho y al elegir vehículo."""
    cliente = api_como(mina)

    despacho = cliente.get(f"{RUTA}{registrado['codigo']}/")
    vehiculos = cliente.get("/api/v1/vehiculos/")

    assert "12345678" not in despacho.content.decode()
    assert "962509881" not in despacho.content.decode()
    conductor = vehiculos.json()["results"][0]["conductor"]
    assert set(conductor) == {"id", "nombres", "apellidos"}


def test_hu05_ca2_8_ajustar_la_salida(api_como, oficina, registrado):
    """CA2.8."""
    respuesta = api_como(oficina).post(
        f"{RUTA}{registrado['codigo']}/confirmar-salida/",
        {"version": registrado["version"], "fecha_hora_salida": "2026-12-20T05:00:00-05:00"},
        format="json",
    )

    assert respuesta.status_code == 200
    assert respuesta.json()["fecha_hora_salida"].startswith("2026-12-20T05:00")


def test_hu05_ca3_1_la_guia_trae_lo_que_se_imprime(api_como, oficina, registrado):
    """CA3.1 y CA3.2: código, vehículo, conductor, ítems con su pedido y bultos."""
    respuesta = api_como(oficina).get(f"{RUTA}{registrado['codigo']}/guia/")

    guia = respuesta.json()
    assert respuesta.status_code == 200
    assert (guia["codigo"], guia["placa"], guia["numero_bultos"]) == (
        registrado["codigo"],
        "VQX903",
        2,
    )
    assert guia["items"][0]["cantidad"] == "6.000"
    assert guia["pedidos"] == registrado["pedidos"]


def test_hu05_ca4_1_el_historial_del_vehiculo_lista_sus_viajes(
    api_como, oficina, registrado, vehiculo
):
    """CA4.1 y CA4.3: salida, llegada, sentido, conductor y estado; y la lista cuenta viajes."""
    cliente = api_como(oficina)

    historial = cliente.get(f"/api/v1/vehiculos/{vehiculo.pk}/historial/").json()
    fila = cliente.get("/api/v1/vehiculos/").json()["results"][0]

    assert historial["results"][0]["codigo"] == registrado["codigo"]
    assert historial["results"][0]["fecha_hora_llegada"] is None
    assert (fila["viajes"], fila["en_viaje"]) == (1, True)


@pytest.mark.parametrize(("filtro", "cuantos"), [("desde=2026-12-19", 1), ("hasta=2026-12-18", 0)])
def test_hu05_ca4_2_el_historial_se_filtra_por_fechas(
    api_como, oficina, registrado, vehiculo, filtro, cuantos
):
    """CA4.2: por el día de la salida en hora de Lima."""
    respuesta = api_como(oficina).get(f"/api/v1/vehiculos/{vehiculo.pk}/historial/?{filtro}")

    assert respuesta.json()["count"] == cuantos


def test_hu05_ca4_1_el_historial_de_un_vehiculo_que_no_existe_responde_404(api_como, oficina):
    """CA4.1."""
    assert api_como(oficina).get("/api/v1/vehiculos/999999/historial/").status_code == 404


def test_hu05_ca4_1_la_unidad_minera_no_ve_el_historial(api_como, mina):
    """RNF11."""
    vehiculo = VehiculoFactory()

    assert api_como(mina).get(f"/api/v1/vehiculos/{vehiculo.pk}/historial/").status_code == 403


def test_hu06_ca1_2_la_mina_confirma_la_recepcion(api_como, mina, registrado):
    """CA1.1 y CA1.2."""
    linea = registrado["lineas"][0]
    respuesta = api_como(mina).post(
        f"{RUTA}{registrado['codigo']}/recepcion/",
        {
            "version": registrado["version"],
            "lineas": [
                {
                    "detalle": linea["id"],
                    "cantidad_recibida": linea["cantidad_enviada"],
                    "estado_recepcion": "CONFORME",
                }
            ],
        },
        format="json",
    )

    assert respuesta.status_code == 200
    assert respuesta.json()["estado"] == "RECIBIDO"


def test_hu06_ca3_1_la_mina_pide_la_reposicion(api_como, mina, registrado):
    """CA3.1: 201."""
    linea = registrado["lineas"][0]
    cliente = api_como(mina)
    ruta = f"{RUTA}{registrado['codigo']}/recepcion/"
    observada = {
        "detalle": linea["id"],
        "cantidad_recibida": "6",
        "estado_recepcion": "DANADO",
        "comentario": "Llegó doblado",
    }
    recibido = cliente.post(
        ruta, {"version": registrado["version"], "lineas": [observada]}, format="json"
    ).json()
    assert recibido["lineas"][0]["puede_reponer"] is True

    respuesta = cliente.post(ruta, {"reponer": linea["item_id"]}, format="json")

    assert respuesta.status_code == 201
    assert respuesta.json()["lineas"][0]["puede_reponer"] is False


def test_hu06_ca3_2_el_pedido_muestra_la_reposicion_ligada_a_la_original(
    api_como, mina, oficina, registrado
):
    """CA3.2: el vínculo entre las dos líneas, con la observación que la originó."""
    cliente = api_como(mina)
    ruta = f"{RUTA}{registrado['codigo']}/recepcion/"
    linea = registrado["lineas"][0]
    observada = {
        "detalle": linea["id"],
        "cantidad_recibida": "6",
        "estado_recepcion": "DANADO",
        "comentario": "Llegó doblado",
    }
    cliente.post(ruta, {"version": registrado["version"], "lineas": [observada]}, format="json")
    cliente.post(ruta, {"reponer": linea["item_id"]}, format="json")

    pedido = api_como(oficina).get(f"/api/v1/pedidos/{linea['pedido_codigo']}/").json()

    original, *_resto, reposicion = pedido["items"]
    assert original["numero_reposicion"] == reposicion["numero"]
    assert reposicion["numero_origen"] == original["numero"]
    assert reposicion["tipo_origen"] == "REPOSICION"
    assert reposicion["observacion"] == "Llegó doblado"


def test_hu06_ca1_1_quien_no_recibe_responde_403(api_como, oficina, registrado):
    """CU-06.1: hacia la mina no confirma la oficina."""
    respuesta = api_como(oficina).post(
        f"{RUTA}{registrado['codigo']}/recepcion/",
        {"version": registrado["version"], "lineas": []},
        format="json",
    )

    assert respuesta.status_code == 403


def test_hu05_ca5_1_anular_con_motivo(api_como, administrador, registrado):
    """CA5.1: también el Administrador."""
    respuesta = api_como(administrador).post(
        f"{RUTA}{registrado['codigo']}/anular/",
        {"version": registrado["version"], "motivo": "Duplicado"},
        format="json",
    )

    assert respuesta.status_code == 200
    assert respuesta.json()["estado"] == "ANULADO"


def test_hu05_ca5_1_la_mina_no_anula_el_despacho_de_la_oficina(api_como, mina, registrado):
    """CA5.1: solo quien lo registró, la oficina o el Administrador."""
    respuesta = api_como(mina).post(
        f"{RUTA}{registrado['codigo']}/anular/",
        {"version": registrado["version"], "motivo": "No"},
        format="json",
    )

    assert respuesta.status_code == 403


def test_hu05_ca5_2_anular_con_version_vieja_responde_409(api_como, oficina, registrado):
    """RN22."""
    respuesta = api_como(oficina).post(
        f"{RUTA}{registrado['codigo']}/anular/", {"version": 99, "motivo": "x"}, format="json"
    )

    assert respuesta.status_code == 409


def test_hu05_ca2_1_la_lista_filtra_por_estado(api_como, oficina, registrado):
    """W15: pestañas por estado."""
    cliente = api_como(oficina)

    en_camino = cliente.get(f"{RUTA}?estado=EN_TRANSITO&sentido=HACIA_MINA").json()
    anulados = cliente.get(f"{RUTA}?estado=ANULADO").json()

    assert en_camino["results"][0]["cantidad_items"] == 1
    assert anulados["count"] == 0
