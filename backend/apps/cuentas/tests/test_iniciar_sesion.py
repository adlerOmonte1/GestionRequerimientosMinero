"""CU-01.1 · Iniciar sesión según el perfil (HU01 CA1.1 a CA1.4), a nivel de caso de uso."""

import datetime as dt

import pytest

from apps.cuentas.services import DatosInicioSesion, IniciarSesion
from core.errores import ValidacionNegocio

from .conftest import CLAVE

pytestmark = pytest.mark.django_db


def _iniciar(username, clave, publicador, reloj):
    caso = IniciarSesion(
        None, DatosInicioSesion(username, clave), publicador=publicador, reloj=reloj
    )
    return caso.ejecutar()


def test_hu01_ca1_1_credenciales_validas_entran_y_reinician_los_intentos(
    oficina, publicador, reloj, eventos
):
    oficina.intentos_fallidos = 3
    oficina.save()

    usuario = _iniciar("OFICINA1", CLAVE, publicador, reloj)

    usuario.refresh_from_db()
    assert usuario.pk == oficina.pk
    assert usuario.rol.nombre == "OFICINA"
    assert usuario.intentos_fallidos == 0
    assert [(e.nombre, e.accion) for e in eventos] == [("InicioSesion", "INICIAR_SESION")]
    assert eventos[0].entidad_id == oficina.pk


def test_hu01_ca1_2_clave_incorrecta_se_rechaza_con_mensaje_generico_y_suma_un_intento(
    oficina, publicador, reloj, eventos
):
    with pytest.raises(ValidacionNegocio) as error:
        _iniciar("oficina1", "otra-clave", publicador, reloj)

    oficina.refresh_from_db()
    assert oficina.intentos_fallidos == 1
    assert [(e.nombre, e.accion) for e in eventos] == [("InicioSesionFallido", "SESION_FALLIDA")]
    assert "clave" not in " ".join(str(e.valores_nuevos) for e in eventos).lower()
    assert str(error.value) == "Usuario o contraseña incorrectos."


def test_hu01_ca1_2_un_usuario_inexistente_recibe_el_mismo_mensaje_que_una_clave_incorrecta(
    oficina, publicador, reloj
):
    with pytest.raises(ValidacionNegocio) as inexistente:
        _iniciar("no-existe", CLAVE, publicador, reloj)
    with pytest.raises(ValidacionNegocio) as incorrecta:
        _iniciar("oficina1", "otra-clave", publicador, reloj)

    assert str(inexistente.value) == str(incorrecta.value)


def test_hu01_ca1_3_al_quinto_fallo_la_cuenta_se_bloquea_aunque_luego_la_clave_sea_correcta(
    oficina, publicador, reloj, eventos
):
    for _ in range(5):
        with pytest.raises(ValidacionNegocio):
            _iniciar("oficina1", "otra-clave", publicador, reloj)

    with pytest.raises(ValidacionNegocio, match="bloqueada"):
        _iniciar("oficina1", CLAVE, publicador, reloj)

    oficina.refresh_from_db()
    assert oficina.bloqueado_hasta == reloj.ahora() + dt.timedelta(minutes=30)
    assert len(eventos) == 6  # los 5 fallos y el intento bloqueado quedan en la auditoría


def test_hu01_ca1_3_pasados_treinta_minutos_la_cuenta_vuelve_a_entrar(oficina, publicador, reloj):
    for _ in range(5):
        with pytest.raises(ValidacionNegocio):
            _iniciar("oficina1", "otra-clave", publicador, reloj)

    reloj.avanzar(31)
    usuario = _iniciar("oficina1", CLAVE, publicador, reloj)

    usuario.refresh_from_db()
    assert usuario.bloqueado_hasta is None
    assert usuario.intentos_fallidos == 0


def test_hu01_ca1_4_un_usuario_desactivado_no_entra(oficina, publicador, reloj):
    oficina.is_active = False
    oficina.save()

    with pytest.raises(ValidacionNegocio, match="desactivada"):
        _iniciar("oficina1", CLAVE, publicador, reloj)


def test_hu01_ca1_4_un_desactivado_con_clave_incorrecta_recibe_el_mensaje_generico(
    oficina, publicador, reloj
):
    oficina.is_active = False
    oficina.save()

    with pytest.raises(ValidacionNegocio) as error:
        _iniciar("oficina1", "otra-clave", publicador, reloj)

    assert str(error.value) == "Usuario o contraseña incorrectos."


@pytest.mark.parametrize(("usuario", "clave"), [("", CLAVE), ("oficina1", "")])
def test_sin_usuario_o_sin_clave_se_pide_completar_los_datos(usuario, clave, publicador, reloj):
    with pytest.raises(ValidacionNegocio, match="Ingrese"):
        _iniciar(usuario, clave, publicador, reloj)
