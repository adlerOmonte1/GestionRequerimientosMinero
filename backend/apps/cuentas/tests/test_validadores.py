"""Validaciones de cuentas que no necesitan la base de datos."""

import pytest

from apps.cuentas.services.usuarios import (
    _generar_clave_temporal,
    normalizar_username,
    validar_username,
)
from common.excepciones import ValidacionNegocio


def test_la_clave_temporal_tiene_doce_caracteres_con_letras_y_numeros_y_nunca_se_repite():
    claves = {_generar_clave_temporal() for _ in range(50)}

    assert len(claves) == 50
    for clave in claves:
        assert len(clave) == 12
        assert any(simbolo.isdigit() for simbolo in clave)
        assert any(simbolo.isalpha() for simbolo in clave)


def test_el_nombre_de_usuario_se_normaliza_a_minusculas_sin_espacios():
    assert normalizar_username("  JPerez ") == "jperez"


@pytest.mark.parametrize("invalido", ["ab", "con espacio", "tilde-ñ", "x" * 51, ""])
def test_un_nombre_de_usuario_invalido_se_rechaza(invalido):
    with pytest.raises(ValidacionNegocio):
        validar_username(invalido)
