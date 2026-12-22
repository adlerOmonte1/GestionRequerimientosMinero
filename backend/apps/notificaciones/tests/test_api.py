"""La bandeja y la suscripción · HU08 · CU-08.1 y CU-08.2 (rutas de la API)."""

import pytest

from apps.notificaciones.models import Notificacion, SuscripcionPush

from .conftest import listar_avisos

pytestmark = pytest.mark.django_db

BANDEJA = "/api/v1/notificaciones/"
SUSCRIPCIONES = "/api/v1/suscripciones-push/"
DEL_NAVEGADOR = {
    "endpoint": "https://fcm.googleapis.com/fcm/send/abc",
    "keys": {"p256dh": "clave-publica", "auth": "secreto"},
}


def test_hu08_ca2_1_la_bandeja_va_de_la_mas_reciente_a_la_mas_antigua(
    api_como, registrar_pedido, mina, oficina
):
    """CA2.1. Se listan de la más reciente a la más antigua, con indicador de leída y contador."""
    primero = registrar_pedido(mina)
    segundo = registrar_pedido(mina)

    bandeja = api_como(oficina).get(BANDEJA).data
    sin_leer = api_como(oficina).get(BANDEJA, {"leida": "false"}).data

    assert [fila["enlace"] for fila in bandeja["results"]] == [
        f"/pedidos/{segundo['codigo']}",
        f"/pedidos/{primero['codigo']}",
    ]
    assert bandeja["results"][0]["leida"] is False
    assert sin_leer["count"] == 2


def test_hu08_ca2_2_abrir_una_la_marca_como_leida(api_como, registrar_pedido, mina, oficina):
    """CA2.2. Dada una notificación, cuando se abre, entonces se marca como leída."""
    registrar_pedido(mina)
    [aviso] = listar_avisos(oficina)

    respuesta = api_como(oficina).post(f"{BANDEJA}{aviso.pk}/leida/")

    assert respuesta.status_code == 200
    assert respuesta.data["leida"] is True
    aviso.refresh_from_db()
    assert aviso.fecha_lectura is not None


def test_hu08_ca2_2_no_se_marca_la_de_otra_persona(
    api_como, registrar_pedido, mina, oficina, otra_de_oficina
):
    """CA2.2. Cada quien marca solo lo suyo."""
    registrar_pedido(mina)
    [ajena] = listar_avisos(otra_de_oficina)

    respuesta = api_como(oficina).post(f"{BANDEJA}{ajena.pk}/leida/")

    assert respuesta.status_code == 404


def test_hu08_ca2_3_marcar_todas_deja_el_contador_en_cero(
    api_como, registrar_pedido, mina, oficina, otra_de_oficina
):
    """CA2.3. Cuando se marcan todas como leídas, entonces el contador queda en cero."""
    registrar_pedido(mina)
    registrar_pedido(mina)

    respuesta = api_como(oficina).post(f"{BANDEJA}marcar-todas/")

    assert respuesta.data == {"marcadas": 2}
    assert api_como(oficina).get(BANDEJA, {"leida": "false"}).data["count"] == 0
    assert api_como(otra_de_oficina).get(BANDEJA, {"leida": "false"}).data["count"] == 2


def test_hu08_ca2_4_sin_suscripcion_el_aviso_igual_esta_en_la_bandeja(
    api_como, registrar_pedido, mina, oficina, django_capture_on_commit_callbacks
):
    """CA2.4. Dado un usuario que rechazó las notificaciones push, entonces la recibe en la
    bandeja."""
    with django_capture_on_commit_callbacks(execute=True):
        registrar_pedido(mina)

    assert api_como(oficina).get(BANDEJA).data["count"] == 1


def test_hu08_ca2_1_sin_sesion_no_hay_bandeja(api):
    """CA2.1. La bandeja es de quien inició sesión."""
    assert api.get(BANDEJA).status_code == 401


def test_hu08_ca1_4_el_navegador_queda_suscrito_a_nombre_de_quien_ingreso(api_como, mina, oficina):
    """CA1.4. Al activar, el navegador queda registrado; en un teléfono compartido pasa al
    último."""
    primera = api_como(mina).post(SUSCRIPCIONES, DEL_NAVEGADOR, format="json")
    segunda = api_como(oficina).post(SUSCRIPCIONES, DEL_NAVEGADOR, format="json")

    assert (primera.status_code, segunda.status_code) == (201, 201)
    [suscripcion] = SuscripcionPush.objects.all()
    assert suscripcion.usuario_id == oficina.pk
    assert suscripcion.activo is True


@pytest.mark.parametrize(
    "direccion",
    ["http://fcm.googleapis.com/a", "https://10.0.0.5/a", "https://db/a", "https://api.local/a"],
)
def test_hu08_ca1_4_no_se_acepta_una_direccion_interna_o_sin_https(api_como, mina, direccion):
    """CA1.4. El servidor solo escribe en direcciones públicas con https."""
    respuesta = api_como(mina).post(
        SUSCRIPCIONES, {**DEL_NAVEGADOR, "endpoint": direccion}, format="json"
    )

    assert respuesta.status_code == 400
    assert SuscripcionPush.objects.count() == 0


def test_hu08_ca1_4_la_api_entrega_la_clave_publica(api_como, mina, settings):
    """CA1.4. El navegador necesita la clave pública para suscribirse."""
    settings.VAPID_PUBLIC_KEY = "BPubli-ca"
    con_clave = api_como(mina).get(f"{SUSCRIPCIONES}clave-publica/").data
    settings.VAPID_PUBLIC_KEY = ""
    sin_clave = api_como(mina).get(f"{SUSCRIPCIONES}clave-publica/").data

    assert con_clave == {"clave_publica": "BPubli-ca"}
    assert sin_clave == {"clave_publica": None}
    assert Notificacion.objects.count() == 0
