"""Reglas puras de cuentas (carpeta reglas/), sin base de datos."""

import pytest

from apps.cuentas.reglas.usuarios import (
    exigir_otro_administrador,
    generar_clave_temporal,
    normalizar_username,
    validar_username,
)
from common.excepciones import ValidacionNegocio


def test_la_clave_temporal_tiene_doce_caracteres_con_letras_y_numeros_y_nunca_se_repite():
    claves = {generar_clave_temporal() for _ in range(50)}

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


def test_hu01_ca2_5_no_puede_quedar_el_sistema_sin_administrador_activo():
    """CA2.5. Dado el único Administrador activo, cuando se intenta desactivarlo o cambiar su
    perfil, entonces el sistema lo impide."""

    with pytest.raises(ValidacionNegocio, match="único Administrador"):
        exigir_otro_administrador(administradores_restantes=0)

    exigir_otro_administrador(administradores_restantes=1)
