"""Contrato HTTP de catalogos: un caso por criterio de aceptación y los permisos de cada ruta.
Las reglas sueltas están en `test_servicios.py` y `test_validadores.py`."""

import pytest

from apps.catalogos.models import ItemCatalogo, TipoVehiculo, UnidadMedida

pytestmark = pytest.mark.django_db

CATALOGOS = "/api/v1/catalogos/"
UNIDADES = f"{CATALOGOS}unidades-medida/"
ITEMS = f"{CATALOGOS}items/"
TALLERES = f"{CATALOGOS}talleres/"
PARAMETROS = f"{CATALOGOS}parametros/"
VEHICULOS = "/api/v1/vehiculos/"
RUTAS = [
    "unidades-medida",
    "categorias-item",
    "items",
    "motivos-no-envio",
    "frentes-area",
    "tipos-equipo",
    "tipos-vehiculo",
    "talleres",
]


def _nombres(respuesta):
    return [registro["nombre"] for registro in respuesta.json()["results"]]


# --- Permisos (RNF11, CG1) ---------------------------------------------------------------------


def test_sin_sesion_todas_las_rutas_responden_401(api):
    for ruta in [*RUTAS, "parametros"]:
        assert api.get(f"{CATALOGOS}{ruta}/").status_code == 401, ruta
    assert api.get(VEHICULOS).status_code == 401


@pytest.mark.parametrize("perfil", ["administrador", "oficina", "mina"])
def test_todos_los_perfiles_leen_cada_catalogo(perfil, request, api_como):
    cliente = api_como(request.getfixturevalue(perfil))

    for ruta in RUTAS:
        assert cliente.get(f"{CATALOGOS}{ruta}/").status_code == 200, ruta


@pytest.mark.parametrize("perfil", ["oficina", "mina"])
def test_los_otros_perfiles_no_escriben_en_los_catalogos(perfil, request, api_como):
    """CG1 · RNF11. Dado un usuario sin permiso sobre una función, cuando intenta acceder a ella
    directamente a la API, entonces el servidor rechaza la solicitud.
    """
    cliente = api_como(request.getfixturevalue(perfil))
    caja = UnidadMedida.objects.get(nombre="caja")
    detalle = f"{UNIDADES}{caja.pk}/"

    assert (
        cliente.post(UNIDADES, {"nombre": "x", "grupo": "PESO"}, format="json").status_code == 403
    )
    assert cliente.patch(detalle, {"nombre": "x"}, format="json").status_code == 403
    assert cliente.post(f"{detalle}desactivar/").status_code == 403
    respuesta = cliente.post(f"{detalle}activar/")
    assert (respuesta.status_code, respuesta.json()["error"]) == (403, "SinPermiso")


@pytest.mark.parametrize("perfil", ["oficina", "mina"])
def test_solo_el_administrador_configura_parametros(perfil, request, api_como):
    cliente = api_como(request.getfixturevalue(perfil))

    assert cliente.get(PARAMETROS).status_code == 403
    cambio = cliente.patch(f"{PARAMETROS}plazo_alerta_urgente_min/", {"valor": "40"}, format="json")
    assert cambio.status_code == 403


@pytest.mark.parametrize("perfil", ["mina", "administrador"])
def test_solo_la_oficina_registra_vehiculos(perfil, request, api_como):
    cliente = api_como(request.getfixturevalue(perfil))

    assert cliente.post(VEHICULOS, {}, format="json").status_code == 403


def test_hu05_ca2_6_la_unidad_minera_lista_los_vehiculos_para_despachar(api_como, mina):
    """CA2.6 (P-18): los necesita para enviar hacia la oficina."""
    assert api_como(mina).get(VEHICULOS).status_code == 200


def test_hu05_ca2_6_el_administrador_consulta_los_vehiculos(api_como, administrador):
    """RNF11."""
    assert api_como(administrador).get(VEHICULOS).status_code == 200


# --- CU-01.4 · Catálogos base ------------------------------------------------------------------


def test_hu01_ca4_1_el_listado_trae_los_valores_iniciales_paginados(api_como, mina):
    """CA4.1. Dado el sistema recién instalado, cuando se consulta cualquier catálogo, entonces
    contiene los valores iniciales del numeral 9.8 de la especificación de requerimientos.
    """

    cuerpo = api_como(mina).get(UNIDADES).json()

    assert cuerpo["count"] == 33
    assert len(cuerpo["results"]) == 20  # la página es de 20
    assert cuerpo["results"][0] == {
        "id": cuerpo["results"][0]["id"],
        "nombre": "unidad",
        "grupo": "CONTEO",
        "orden": 1,
        "activo": True,
    }


def test_hu01_ca4_2_el_administrador_agrega_edita_desactiva_y_activa(api_como, administrador):
    """CA4.2. Dado el Administrador en un catálogo, cuando agrega o desactiva un valor, entonces el
    cambio se refleja en los formularios sin alterar los registros anteriores que lo usan.
    """
    cliente = api_como(administrador)
    frentes = f"{CATALOGOS}frentes-area/"

    creado = cliente.post(frentes, {"nombre": "Laboratorio"}, format="json")
    assert (creado.status_code, creado.json()["activo"]) == (201, True)
    detalle = f"{frentes}{creado.json()['id']}/"

    editado = cliente.patch(detalle, {"nombre": "Laboratorio químico"}, format="json")
    assert (editado.status_code, editado.json()["nombre"]) == (200, "Laboratorio químico")

    assert cliente.post(f"{detalle}desactivar/").json()["activo"] is False
    assert "Laboratorio químico" not in _nombres(cliente.get(frentes))  # el formulario no lo ofrece
    todos = cliente.get(frentes, {"incluir_inactivos": "true"})
    assert "Laboratorio químico" in _nombres(todos)
    assert cliente.post(f"{detalle}activar/").json()["activo"] is True


def test_hu01_ca4_2_el_grupo_de_la_unidad_se_valida(api_como, administrador):
    """CA4.2. Dado el Administrador en un catálogo, cuando agrega o desactiva un valor, entonces el
    cambio se refleja en los formularios sin alterar los registros anteriores que lo usan.
    """
    cliente = api_como(administrador)

    bien = cliente.post(
        UNIDADES, {"nombre": "bobina", "grupo": "EMPAQUE", "orden": 40}, format="json"
    )
    mal = cliente.post(UNIDADES, {"nombre": "tramo", "grupo": "COLOR"}, format="json")

    assert (bien.status_code, bien.json()["orden"]) == (201, 40)
    assert mal.status_code == 400
    assert "grupo" in mal.json()["campos"]


def test_hu01_ca4_3_un_valor_repetido_responde_400_con_el_campo(api_como, administrador):
    """CA4.3. Dado un valor ya existente, escrito con otras mayúsculas o tildes, cuando se intenta
    agregarlo de nuevo, entonces el sistema lo impide.
    """

    respuesta = api_como(administrador).post(
        f"{CATALOGOS}tipos-vehiculo/", {"nombre": "CAMION", "clase": "MAYOR"}, format="json"
    )

    assert respuesta.status_code == 400
    assert respuesta.json() == {
        "error": "ValidacionNegocio",
        "mensaje": "Ya existe un valor con ese nombre en tipos de vehículo.",
        "campo": "nombre",
    }


def test_hu01_ca4_4_no_existe_la_ruta_para_eliminar(api_como, administrador):
    """CA4.4. Dado un valor en uso, cuando se intenta eliminarlo, entonces el sistema solo permite
    desactivarlo.
    """
    caja = UnidadMedida.objects.get(nombre="caja")

    respuesta = api_como(administrador).delete(f"{UNIDADES}{caja.pk}/")

    assert respuesta.status_code == 405
    assert UnidadMedida.objects.filter(pk=caja.pk).exists()


def test_un_valor_que_no_existe_responde_404(api_como, administrador):
    assert api_como(administrador).post(f"{UNIDADES}999999/desactivar/").status_code == 404


# --- CU-01.5 · Ítems ---------------------------------------------------------------------------


def test_hu01_ca5_3_un_item_desactivado_deja_de_sugerirse(api_como, administrador, mina):
    """CA5.3. Dada una descripción incorporada por error, cuando el Administrador la desactiva,
    entonces deja de sugerirse sin alterar los pedidos que la usaron.
    """
    cliente = api_como(administrador)
    caja = UnidadMedida.objects.get(nombre="caja")
    bueno = cliente.post(
        ITEMS, {"nombre": "Clavos de 3 pulgadas", "unidad_medida": caja.pk}, format="json"
    ).json()
    error = cliente.post(ITEMS, {"nombre": "Clavos de 3 pulgadsa"}, format="json").json()
    assert cliente.post(f"{ITEMS}{error['id']}/desactivar/").status_code == 200

    sugerencias = api_como(mina).get(ITEMS, {"buscar": "CLÁVOS"}).json()

    assert [item["id"] for item in sugerencias["results"]] == [bueno["id"]]
    assert sugerencias["results"][0]["unidad_medida"] == caja.pk
    assert ItemCatalogo.objects.count() == 2  # el desactivado se conserva


def test_un_item_con_una_unidad_desactivada_se_rechaza(api_como, administrador):
    caja = UnidadMedida.objects.get(nombre="caja")
    caja.activo = False
    caja.save()

    respuesta = api_como(administrador).post(
        ITEMS, {"nombre": "Clavos", "unidad_medida": caja.pk}, format="json"
    )

    assert respuesta.status_code == 400
    assert "unidad_medida" in respuesta.json()["campos"]


# --- CU-07.5 · Talleres ------------------------------------------------------------------------


def test_hu07_ca5_1_la_oficina_registra_un_taller_con_nombre_y_telefono(api_como, oficina):
    """CU-07.5 CA5.1. Dado un usuario de oficina, cuando registra un taller con nombre y teléfono,
    entonces queda disponible para las órdenes.
    """
    cliente = api_como(oficina)

    respuesta = cliente.post(TALLERES, {"nombre": "Taller Andino", "telefono": "054-123456"})

    assert (respuesta.status_code, respuesta.json()["telefono"]) == (201, "054-123456")
    assert _nombres(cliente.get(TALLERES)) == ["Taller Andino"]
    detalle = f"{TALLERES}{respuesta.json()['id']}/"
    assert cliente.patch(detalle, {"telefono": "1"}, format="json").status_code == 403
    assert cliente.post(f"{detalle}desactivar/").status_code == 403


def test_hu07_ca5_3_un_taller_repetido_responde_400(api_como, oficina):
    """CU-07.5 CA5.3. Dado un nombre de taller igual a uno existente, cuando se intenta registrar,
    entonces el sistema advierte la posible duplicidad antes de guardar.
    """
    cliente = api_como(oficina)
    cliente.post(TALLERES, {"nombre": "Taller Andino"})

    respuesta = cliente.post(TALLERES, {"nombre": "taller  ANDINO"})

    assert respuesta.status_code == 400
    assert respuesta.json()["mensaje"] == "Ya existe un valor con ese nombre en talleres externos."


def test_la_oficina_no_agrega_valores_a_los_otros_catalogos(api_como, oficina):
    respuesta = api_como(oficina).post(f"{CATALOGOS}frentes-area/", {"nombre": "Otro"})

    assert respuesta.status_code == 403


# --- CU-01.6 · Parámetros ----------------------------------------------------------------------


def test_hu01_ca6_1_el_administrador_lista_y_cambia_un_parametro(api_como, administrador):
    """CA6.1. Dado el Administrador en los parámetros, cuando modifica el plazo de alerta de los
    pedidos urgentes o de los regulares, entonces las alertas posteriores usan el nuevo plazo.
    """
    cliente = api_como(administrador)
    assert cliente.get(PARAMETROS).json()["count"] == 6

    respuesta = cliente.patch(
        f"{PARAMETROS}plazo_alerta_urgente_min/", {"valor": "45"}, format="json"
    )

    assert respuesta.status_code == 200
    assert (respuesta.json()["valor"], respuesta.json()["usuario_actualizacion"]) == (
        "45",
        administrador.pk,
    )


@pytest.mark.parametrize("valor_enviado", ["", "0", "-5"])
def test_hu01_ca6_2_un_valor_vacio_cero_o_negativo_responde_400(
    valor_enviado, api_como, administrador
):
    """CA6.2. Dado un valor vacío, cero o negativo, cuando se intenta guardar, entonces el sistema
    lo rechaza con un mensaje claro.
    """

    respuesta = api_como(administrador).patch(
        f"{PARAMETROS}plazo_alerta_urgente_min/", {"valor": valor_enviado}, format="json"
    )

    assert respuesta.status_code == 400
    assert (respuesta.json()["error"], respuesta.json()["campo"]) == ("ValidacionNegocio", "valor")


def test_los_parametros_no_se_crean_ni_se_borran(api_como, administrador):
    cliente = api_como(administrador)

    assert (
        cliente.patch(f"{PARAMETROS}no_existe/", {"valor": "1"}, format="json").status_code == 404
    )
    assert cliente.delete(f"{PARAMETROS}plazo_alerta_urgente_min/").status_code == 405
    assert cliente.post(PARAMETROS, {"clave": "x", "valor": "1"}, format="json").status_code == 405


# --- CU-05.1 · Vehículos -----------------------------------------------------------------------


@pytest.fixture
def cuerpo_del_vehiculo(db):
    return {
        "placa": "abc-123",
        "tipo_vehiculo": TipoVehiculo.objects.get(nombre="Camioneta").pk,
        "titularidad": "PROPIO",
        "observacion": "Hilux blanca",
        "conductor": {
            "nombres": "Luis",
            "apellidos": "Quispe Rojas",
            "dni": "45678912",
            "telefono": "987654321",
        },
    }


def test_hu05_ca1_1_registrar_responde_201_con_la_clase_y_el_conductor(
    api_como, oficina, cuerpo_del_vehiculo
):
    """CA1.1. Dado un usuario de oficina, cuando registra placa, tipo, titularidad y nombres y
    apellidos del conductor, entonces el vehículo queda en el catálogo con su clase (menor o
    mayor) calculada según el tipo.
    """
    cliente = api_como(oficina)

    respuesta = cliente.post(VEHICULOS, cuerpo_del_vehiculo, format="json")

    assert respuesta.status_code == 201
    vehiculo = respuesta.json()
    assert (vehiculo["placa"], vehiculo["clase"], vehiculo["tipo_vehiculo_nombre"]) == (
        "ABC123",
        "MENOR",
        "Camioneta",
    )
    assert vehiculo["conductor"]["dni"] == "45678912"
    assert [
        vehiculo["placa"]
        for vehiculo in cliente.get(VEHICULOS, {"placa": "abc-1"}).json()["results"]
    ] == ["ABC123"]


def test_hu05_ca1_2_una_placa_repetida_responde_400(api_como, oficina, cuerpo_del_vehiculo):
    """CA1.2. Dada una placa ya registrada, escrita con otras mayúsculas, espacios o guiones,
    cuando se intenta registrar de nuevo, entonces el sistema lo impide.
    """
    cliente = api_como(oficina)
    cliente.post(VEHICULOS, cuerpo_del_vehiculo, format="json")
    otro_conductor = {"nombres": "Ana", "apellidos": "Soto"}

    respuesta = cliente.post(
        VEHICULOS, {**cuerpo_del_vehiculo, "placa": "ABC 123", "conductor": otro_conductor},
        format="json",
    )  # fmt: skip

    assert (respuesta.status_code, respuesta.json()["campo"]) == (400, "placa")


def test_hu05_ca1_3_un_alquilado_sin_propietario_responde_400(
    api_como, oficina, cuerpo_del_vehiculo
):
    """CA1.3. Dado un vehículo que no es propio, cuando se registra sin propietario o empresa,
    entonces el sistema exige ese dato.
    """
    cuerpo_del_vehiculo["titularidad"] = "ALQUILADO"

    respuesta = api_como(oficina).post(VEHICULOS, cuerpo_del_vehiculo, format="json")

    assert (respuesta.status_code, respuesta.json()["campo"]) == (400, "propietario")


def test_faltan_datos_obligatorios_del_vehiculo_responde_400(api_como, oficina):
    respuesta = api_como(oficina).post(VEHICULOS, {"placa": "ABC123"}, format="json")

    assert respuesta.status_code == 400
    assert {"tipo_vehiculo", "titularidad", "conductor"} <= set(respuesta.json()["campos"])
