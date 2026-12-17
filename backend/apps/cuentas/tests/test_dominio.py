"""Reglas puras de cuentas, sin base de datos."""

import datetime as dt
from types import SimpleNamespace

import pytest

from apps.cuentas.domain.clave_temporal import generar_clave_temporal
from apps.cuentas.domain.politica_de_bloqueo import PoliticaDeBloqueo
from apps.cuentas.domain.reglas_de_usuario import (
    exigir_otro_administrador,
    normalizar_username,
    validar_username,
)
from core.errores import ValidacionNegocio

AHORA = dt.datetime(2026, 12, 18, 10, 0, tzinfo=dt.UTC)


def _usuario(intentos=0, bloqueado_hasta=None):
    return SimpleNamespace(intentos_fallidos=intentos, bloqueado_hasta=bloqueado_hasta)


def test_hu01_ca1_3_el_quinto_fallo_bloquea_por_treinta_minutos():
    politica = PoliticaDeBloqueo(intentos_maximos=5, minutos_de_bloqueo=30)
    usuario = _usuario(intentos=4)

    politica.registrar_fallo(usuario, AHORA)

    assert usuario.intentos_fallidos == 5
    assert usuario.bloqueado_hasta == AHORA + dt.timedelta(minutes=30)
    assert politica.esta_bloqueado(usuario, AHORA)


def test_antes_del_quinto_fallo_la_cuenta_no_se_bloquea():
    politica = PoliticaDeBloqueo(5, 30)
    usuario = _usuario(intentos=3)

    politica.registrar_fallo(usuario, AHORA)

    assert usuario.intentos_fallidos == 4
    assert usuario.bloqueado_hasta is None


def test_pasados_los_treinta_minutos_el_bloqueo_se_libera_y_los_intentos_vuelven_a_cero():
    politica = PoliticaDeBloqueo(5, 30)
    usuario = _usuario(intentos=5, bloqueado_hasta=AHORA)

    politica.liberar_si_vencio(usuario, AHORA + dt.timedelta(minutes=1))

    assert usuario.bloqueado_hasta is None
    assert usuario.intentos_fallidos == 0


def test_un_ingreso_correcto_reinicia_los_intentos():
    politica = PoliticaDeBloqueo(5, 30)
    usuario = _usuario(intentos=3)

    politica.reiniciar(usuario)

    assert usuario.intentos_fallidos == 0


def test_la_clave_temporal_tiene_doce_caracteres_con_letras_y_numeros_y_nunca_se_repite():
    claves = {generar_clave_temporal() for _ in range(50)}

    assert len(claves) == 50
    for clave in claves:
        assert len(clave) == 12
        assert any(c.isdigit() for c in clave)
        assert any(c.isalpha() for c in clave)


def test_el_nombre_de_usuario_se_normaliza_a_minusculas_sin_espacios():
    assert normalizar_username("  JPerez ") == "jperez"


@pytest.mark.parametrize("invalido", ["ab", "con espacio", "tilde-ñ", "x" * 51, ""])
def test_un_nombre_de_usuario_invalido_se_rechaza(invalido):
    with pytest.raises(ValidacionNegocio):
        validar_username(invalido)


def test_hu01_ca2_5_no_puede_quedar_el_sistema_sin_administrador_activo():
    with pytest.raises(ValidacionNegocio, match="único Administrador"):
        exigir_otro_administrador(administradores_restantes=0)

    exigir_otro_administrador(administradores_restantes=1)
