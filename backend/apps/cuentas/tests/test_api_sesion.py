"""API de sesión: /sesion/csrf, iniciar, cerrar, actual y cambiar-clave (CU-01.1 y CU-01.3)."""

import datetime as dt

import pytest
from django.conf import settings
from django.contrib.sessions.models import Session
from django.utils import timezone
from rest_framework.test import APIClient

from .conftest import CLAVE

pytestmark = pytest.mark.django_db

CSRF = "/api/v1/sesion/csrf/"
INICIAR = "/api/v1/sesion/iniciar/"
CERRAR = "/api/v1/sesion/cerrar/"
ACTUAL = "/api/v1/sesion/actual/"
CAMBIAR_CLAVE = "/api/v1/sesion/cambiar-clave/"


def test_el_endpoint_csrf_entrega_la_cookie(cliente):
    respuesta = cliente.get(CSRF)

    assert respuesta.status_code == 200
    assert "csrftoken" in respuesta.cookies


def test_iniciar_sesion_sin_token_csrf_se_rechaza():
    cliente = APIClient(enforce_csrf_checks=True)

    respuesta = cliente.post(INICIAR, {"username": "x", "clave": "y"}, format="json")

    assert respuesta.status_code == 403
    assert respuesta.json()["error"] == "SinPermiso"


def test_hu01_ca1_1_inicia_sesion_con_cookie_httponly_y_ve_su_perfil(oficina):
    """CA1.1. Dado un usuario activo con credenciales válidas, cuando inicia sesión, entonces
    ingresa
    al sistema y ve únicamente las opciones de su perfil.
    """

    cliente = APIClient(enforce_csrf_checks=True)
    token = cliente.get(CSRF).cookies["csrftoken"].value

    respuesta = cliente.post(
        INICIAR, {"username": "oficina1", "clave": CLAVE}, format="json", HTTP_X_CSRFTOKEN=token
    )

    assert respuesta.status_code == 200
    assert respuesta.json()["rol"] == "OFICINA"
    assert respuesta.cookies["sessionid"]["httponly"]
    assert "password" not in respuesta.json()
    assert cliente.get(ACTUAL).json()["username"] == "oficina1"


def test_hu01_ca1_2_credenciales_invalidas_responden_400_con_mensaje_generico(oficina, cliente):
    """CA1.2. Dadas credenciales inválidas, cuando se intenta iniciar sesión, entonces el sistema
    rechaza el ingreso con un mensaje que no revela cuál de los datos es incorrecto.
    """

    respuesta = cliente.post(INICIAR, {"username": "oficina1", "clave": "mala"}, format="json")

    assert respuesta.status_code == 400
    assert respuesta.json() == {
        "error": "ValidacionNegocio",
        "mensaje": "Usuario o contraseña incorrectos.",
    }


def test_hu01_ca1_3_la_cuenta_bloqueada_responde_400(oficina, cliente):
    """CA1.3. Dado un usuario con cinco intentos fallidos consecutivos, cuando intenta ingresar de
    nuevo, entonces la cuenta queda bloqueada temporalmente y los intentos quedan en la auditoría
    (RNF22).
    """

    for _ in range(5):
        cliente.post(INICIAR, {"username": "oficina1", "clave": "mala"}, format="json")

    respuesta = cliente.post(INICIAR, {"username": "oficina1", "clave": CLAVE}, format="json")

    assert respuesta.status_code == 400
    assert "bloqueada" in respuesta.json()["mensaje"]


def test_los_datos_sin_formato_responden_400_con_los_campos(cliente):
    respuesta = cliente.post(INICIAR, {}, format="json")

    assert respuesta.status_code == 400
    assert set(respuesta.json()["campos"]) == {"username", "clave"}


def test_hu01_ca1_5_la_sesion_vence_por_inactividad_con_401(oficina, cliente_de):
    """CA1.5. Dada una sesión sin actividad durante el plazo configurado, cuando el usuario realiza
    una
    operación, entonces se le pide iniciar sesión otra vez (RNF22).
    """

    cliente = cliente_de(oficina)
    assert cliente.get(ACTUAL).status_code == 200

    Session.objects.update(expire_date=timezone.now() - dt.timedelta(minutes=1))

    assert cliente.get(ACTUAL).status_code == 401


def test_hu01_ca1_5_el_plazo_es_de_480_minutos_y_se_renueva_con_cada_peticion():
    """CA1.5. Dada una sesión sin actividad durante el plazo configurado, cuando el usuario realiza
    una
    operación, entonces se le pide iniciar sesión otra vez (RNF22).
    """

    assert settings.SESSION_COOKIE_AGE == 480 * 60
    assert settings.SESSION_SAVE_EVERY_REQUEST


def test_sin_sesion_las_rutas_protegidas_responden_401(cliente):
    respuesta = cliente.get(ACTUAL)

    assert respuesta.status_code == 401
    assert respuesta.json()["error"] == "NoAutenticado"


def test_cerrar_sesion_invalida_la_cookie(oficina, cliente_de):
    cliente = cliente_de(oficina)

    assert cliente.post(CERRAR).status_code == 204
    assert cliente.get(ACTUAL).status_code == 401


def test_hu01_ca3_4_con_clave_temporal_solo_se_puede_cambiar_la_clave_o_cerrar_sesion(
    oficina, cliente_de
):
    """CA3.4. Dado un usuario que olvidó su contraseña o está bloqueado, cuando el Administrador la
    restablece, entonces el sistema genera una contraseña temporal, exige cambiarla en el primer
    ingreso y nunca muestra la anterior.
    """

    oficina.debe_cambiar_clave = True
    oficina.save()
    cliente = cliente_de(oficina)

    assert cliente.get(ACTUAL).json()["debe_cambiar_clave"] is True
    bloqueada = cliente.get("/api/v1/usuarios/")
    assert bloqueada.status_code == 403
    assert "contraseña temporal" in bloqueada.json()["mensaje"]

    respuesta = cliente.post(
        CAMBIAR_CLAVE, {"clave_actual": CLAVE, "clave_nueva": "Nueva-clave-456"}, format="json"
    )

    assert respuesta.status_code == 200
    assert cliente.get(ACTUAL).json()["debe_cambiar_clave"] is False  # la sesión sigue abierta


def test_cambiar_la_clave_con_una_nueva_debil_responde_400_con_el_campo(oficina, cliente_de):
    respuesta = cliente_de(oficina).post(
        CAMBIAR_CLAVE, {"clave_actual": CLAVE, "clave_nueva": "123"}, format="json"
    )

    assert respuesta.status_code == 400
    assert respuesta.json()["campo"] == "clave_nueva"
