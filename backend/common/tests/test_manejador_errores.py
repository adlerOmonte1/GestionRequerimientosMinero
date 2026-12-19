"""ManejadorErrores (D08 §3.3): cada error se convierte en JSON con mensaje en español."""

import pytest
from django.core.exceptions import ObjectDoesNotExist
from rest_framework import exceptions

from common.excepciones import (
    ConflictoVersion,
    SinPermiso,
    TransicionNoPermitida,
    ValidacionNegocio,
)
from common.manejador_errores import manejar_errores


@pytest.mark.parametrize(
    ("error", "estado"),
    [
        (ValidacionNegocio("Dato inválido."), 400),
        (SinPermiso("No permitido."), 403),
        (TransicionNoPermitida("Estado no admitido."), 409),
        (ConflictoVersion("Otro usuario lo cambió."), 409),
    ],
)
def test_los_errores_de_negocio_llevan_su_codigo_http_y_su_mensaje(error, estado):
    respuesta = manejar_errores(error, {})

    assert respuesta.status_code == estado
    assert respuesta.data == {"error": type(error).__name__, "mensaje": str(error)}


def test_el_error_de_negocio_puede_indicar_el_campo():
    respuesta = manejar_errores(ValidacionNegocio("Ya existe.", campo="username"), {})

    assert respuesta.data["campo"] == "username"


def test_sin_sesion_responde_401_con_mensaje_en_espanol():
    respuesta = manejar_errores(exceptions.NotAuthenticated(), {})

    assert respuesta.status_code == 401
    assert respuesta.data["error"] == "NoAutenticado"


def test_permiso_denegado_responde_403_como_sin_permiso():
    respuesta = manejar_errores(exceptions.PermissionDenied("Solo el Administrador."), {})

    assert respuesta.status_code == 403
    assert respuesta.data == {"error": "SinPermiso", "mensaje": "Solo el Administrador."}


def test_un_registro_inexistente_responde_404():
    respuesta = manejar_errores(ObjectDoesNotExist(), {})

    assert respuesta.status_code == 404
    assert respuesta.data["error"] == "NoEncontrado"


def test_los_errores_de_formato_del_serializer_se_agrupan_por_campo():
    respuesta = manejar_errores(exceptions.ValidationError({"username": ["Obligatorio."]}), {})

    assert respuesta.status_code == 400
    assert respuesta.data["error"] == "ValidacionNegocio"
    assert respuesta.data["campos"] == {"username": ["Obligatorio."]}
