"""Las rutas de mantenimiento: éxito, 400, 403, 404 y 409 (CG2 y CG3)."""

from datetime import date
from io import BytesIO

import pytest
from django.core.files.uploadedfile import SimpleUploadedFile
from PIL import Image

pytestmark = pytest.mark.django_db

ORDENES = "/api/v1/ordenes/"
EQUIPOS = "/api/v1/equipos/"


def _crear_foto() -> SimpleUploadedFile:
    contenido = BytesIO()
    Image.new("RGB", (30, 30), "orange").save(contenido, "JPEG")
    return SimpleUploadedFile("falla.jpg", contenido.getvalue(), content_type="image/jpeg")


def _cuerpo_de_la_falla(equipo, **cambios):
    cuerpo = {
        "equipo": equipo.pk,
        "falla_observada": "No arranca",
        "fecha_falla": date.today().isoformat(),
        "detiene_operacion": True,
    }
    cuerpo.update(cambios)
    return cuerpo


@pytest.fixture
def reportada(api_como, mina, equipo):
    respuesta = api_como(mina).post(ORDENES, _cuerpo_de_la_falla(equipo), format="json")
    return respuesta.json()


def test_hu07_ca1_1_reportar_responde_201_y_deja_el_aviso(api_como, mina, oficina, equipo):
    """CA1.1: el aviso llega a la oficina con el enlace a la orden."""
    respuesta = api_como(mina).post(ORDENES, _cuerpo_de_la_falla(equipo), format="json")

    assert respuesta.status_code == 201
    assert respuesta.json()["estado"] == "REPORTADO"
    aviso = api_como(oficina).get("/api/v1/notificaciones/").json()["results"][0]
    assert aviso["enlace"] == f"/mantenimiento/{respuesta.json()['codigo']}"


def test_hu07_ca1_1_la_oficina_no_reporta_fallas(api_como, oficina, equipo):
    """CA1.1 · RNF11: reporta la unidad minera."""
    respuesta = api_como(oficina).post(ORDENES, _cuerpo_de_la_falla(equipo), format="json")

    assert respuesta.status_code == 403


def test_hu07_ca1_2_la_mina_registra_un_equipo_nuevo(api_como, mina, equipo):
    """CA1.2."""
    cuerpo = {"tipo_equipo": equipo.tipo_equipo_id, "marca": "Honda"}

    respuesta = api_como(mina).post(EQUIPOS, cuerpo, format="json")

    assert respuesta.status_code == 201
    assert respuesta.json()["nombre"].endswith("Honda")


def test_hu07_ca1_3_la_segunda_orden_responde_400(api_como, mina, equipo, reportada):
    """CA1.3."""
    respuesta = api_como(mina).post(ORDENES, _cuerpo_de_la_falla(equipo), format="json")

    assert respuesta.status_code == 400
    assert reportada["codigo"] in respuesta.json()["mensaje"]


def test_hu07_ca1_1_la_foto_se_guarda_y_se_descarga(api_como, mina, equipo, settings, tmp_path):
    """CA1.1: con foto, el cuerpo va como formulario."""
    settings.MEDIA_ROOT = tmp_path
    cuerpo = _cuerpo_de_la_falla(equipo)
    cuerpo["foto"] = _crear_foto()

    respuesta = api_como(mina).post(ORDENES, cuerpo, format="multipart")

    codigo = respuesta.json()["codigo"]
    assert respuesta.json()["tiene_foto"] is True
    assert api_como(mina).get(f"{ORDENES}{codigo}/foto/").status_code == 200


def test_hu07_ca2_1_la_oficina_no_ve_acciones_de_la_mina(api_como, oficina, reportada):
    """CA2.1: cada perfil recibe solo lo que puede hacer."""
    respuesta = api_como(oficina).get(f"{ORDENES}{reportada['codigo']}/")

    assert respuesta.json()["acciones"] == []


def test_hu07_ca2_2_una_transicion_no_permitida_responde_409(api_como, oficina, reportada):
    """CA2.2."""
    cuerpo = {"evento": "no_requiere_taller", "comentario": "x", "version": reportada["version"]}

    respuesta = api_como(oficina).post(
        f"{ORDENES}{reportada['codigo']}/cambiar-etapa/", cuerpo, format="json"
    )

    assert respuesta.status_code == 409
    assert respuesta.json()["error"] == "TransicionNoPermitida"


def test_hu07_ca2_4_la_mina_cierra_la_orden(api_como, mina, reportada):
    """CA2.4."""
    cuerpo = {"evento": "resolver_en_mina", "comentario": "Fusible", "version": 1}

    respuesta = api_como(mina).post(
        f"{ORDENES}{reportada['codigo']}/cambiar-etapa/", cuerpo, format="json"
    )

    assert respuesta.status_code == 200
    assert respuesta.json()["estado"] == "EN_OPERACION"


def test_hu07_ca6_1_la_mina_no_da_de_baja(api_como, mina, reportada):
    """CA6.1 · RNF11."""
    respuesta = api_como(mina).post(
        f"{ORDENES}{reportada['codigo']}/dar-de-baja/", {"version": 1}, format="json"
    )

    assert respuesta.status_code == 403


def test_hu07_ca7_1_los_tiempos_son_de_oficina_y_administrador(api_como, oficina, mina, reportada):
    """CA7.1."""
    ruta = f"{ORDENES}{reportada['codigo']}/tiempos/"

    assert api_como(mina).get(ruta).status_code == 403
    respuesta = api_como(oficina).get(ruta)
    assert len(respuesta.json()["etapas"]) == 6


def test_hu07_ca8_1_la_ubicacion_lista_las_ordenes_abiertas(api_como, oficina, reportada):
    """CA8.1."""
    respuesta = api_como(oficina).get(f"{EQUIPOS}ubicacion/")

    fila = respuesta.json()["results"][0]
    assert (fila["codigo"], fila["ubicacion"]) == (reportada["codigo"], "UNIDAD_MINERA")


def test_hu07_ca8_2_la_lista_filtra_por_estado_y_tipo(api_como, oficina, equipo, reportada):
    """CA8.2."""
    cliente = api_como(oficina)

    sin_resultados = cliente.get(f"{ORDENES}?estado=EN_TALLER")
    del_tipo = cliente.get(f"{ORDENES}?tipo_equipo={equipo.tipo_equipo_id}&situacion=abiertas")

    assert sin_resultados.json()["count"] == 0
    assert del_tipo.json()["count"] == 1


def test_hu07_ca8_3_el_equipo_muestra_sus_ordenes(api_como, mina, equipo, reportada):
    """CA8.3."""
    respuesta = api_como(mina).get(f"{EQUIPOS}{equipo.pk}/historial/")

    assert respuesta.json()["results"][0]["codigo"] == reportada["codigo"]


def test_hu07_ca8_1_la_lista_de_equipos_dice_cual_tiene_orden(
    api_como, mina, reportada, crear_equipo
):
    """CA8.1 y CA1.3: para no elegir un equipo ya reportado."""
    libre = crear_equipo()

    respuesta = api_como(mina).get(f"{EQUIPOS}?activo=1")

    ordenes_por_equipo = {}
    for fila in respuesta.json()["results"]:
        ordenes_por_equipo[fila["id"]] = fila["orden_abierta"]
    assert ordenes_por_equipo.pop(libre.pk) is None
    assert list(ordenes_por_equipo.values())[0]["codigo"] == reportada["codigo"]
