"""Validaciones de formato de catalogos, sin base de datos: nombres, placas, DNI y parámetros."""

import pytest

from apps.catalogos.services.validadores import (
    limpiar_nombre,
    normalizar_placa,
    validar_dni,
    validar_placa,
    validar_valor_de_parametro,
)
from common.excepciones import ValidacionNegocio


def _rechazo(funcion, *args) -> ValidacionNegocio:
    with pytest.raises(ValidacionNegocio) as error:
        funcion(*args)
    return error.value


def test_el_nombre_queda_con_un_solo_espacio_entre_palabras():
    assert limpiar_nombre("  Clavos   de 3  pulgadas ") == "Clavos de 3 pulgadas"
    assert _rechazo(limpiar_nombre, "   ").campo == "nombre"


@pytest.mark.parametrize(
    ("escrita", "guardada"),
    [("abc-123", "ABC123"), (" ab c 123 ", "ABC123"), ("V1A-234", "V1A234"), ("ABC123", "ABC123")],
)
def test_hu05_ca1_2_la_placa_se_guarda_en_mayusculas_sin_espacios_ni_guiones(escrita, guardada):
    """CA1.2. Dada una placa ya registrada, escrita con otras mayúsculas, espacios o guiones,
    cuando se intenta registrar de nuevo, entonces el sistema lo impide.
    """

    assert normalizar_placa(escrita) == guardada
    assert validar_placa(escrita) == guardada


@pytest.mark.parametrize("placa", ["", "AB", "ABC_123", "ABCDEFGHIJK", "ÑAB123"])
def test_hu05_ca1_2_una_placa_vacia_o_con_simbolos_no_es_valida(placa):
    """CA1.2. Dada una placa ya registrada, escrita con otras mayúsculas, espacios o guiones,
    cuando se intenta registrar de nuevo, entonces el sistema lo impide.
    """

    assert _rechazo(validar_placa, placa).campo == "placa"


def test_el_dni_es_opcional_y_si_se_escribe_tiene_ocho_cifras():
    assert validar_dni("") is None
    assert validar_dni("45678912") == "45678912"
    for dni in ("1234567", "123456789", "12345a78"):
        assert _rechazo(validar_dni, dni).campo == "conductor.dni"


@pytest.mark.parametrize("texto_del_valor", ["", "   ", "0", "-5", "abc", "3.5", "1,5"])
def test_hu01_ca6_2_un_entero_vacio_cero_negativo_o_con_letras_se_rechaza(texto_del_valor):
    """CA6.2. Dado un valor vacío, cero o negativo, cuando se intenta guardar, entonces el sistema
    lo rechaza con un mensaje claro.
    """

    error = _rechazo(validar_valor_de_parametro, "ENTERO", texto_del_valor)

    assert error.campo == "valor"
    assert error.mensaje.startswith(("El valor debe ser", "Escriba un valor"))


@pytest.mark.parametrize("texto_del_valor", ["0", "0.0", "-0.5", "", "uno"])
def test_hu01_ca6_2_un_decimal_cero_negativo_o_vacio_se_rechaza(texto_del_valor):
    """CA6.2. Dado un valor vacío, cero o negativo, cuando se intenta guardar, entonces el sistema
    lo rechaza con un mensaje claro.
    """

    assert _rechazo(validar_valor_de_parametro, "DECIMAL", texto_del_valor).campo == "valor"


def test_hu01_ca6_2_los_valores_correctos_se_guardan_limpios():
    """CA6.2. Dado un valor vacío, cero o negativo, cuando se intenta guardar, entonces el sistema
    lo rechaza con un mensaje claro. (Un valor correcto sí pasa.)
    """

    assert validar_valor_de_parametro("ENTERO", " 45 ") == "45"
    assert validar_valor_de_parametro("DECIMAL", "1.5") == "1.5"
    assert validar_valor_de_parametro("BOOLEANO", "TRUE") == "true"
    assert _rechazo(validar_valor_de_parametro, "BOOLEANO", "quizás").campo == "valor"
    assert _rechazo(validar_valor_de_parametro, "TEXTO", "  ").campo == "valor"
