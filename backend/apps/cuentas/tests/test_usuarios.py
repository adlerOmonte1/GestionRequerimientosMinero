"""CU-01.2 · Gestionar usuarios (CA2.1 a CA2.5) y CU-01.3 · restablecer la clave (CA3.4)."""

import pytest

from apps.cuentas.models import Usuario
from apps.cuentas.services import (
    ActivarUsuario,
    CambiarClave,
    CrearUsuario,
    DatosCambioClave,
    DatosEdicionUsuario,
    DatosInicioSesion,
    DatosNuevoUsuario,
    DesactivarUsuario,
    EditarUsuario,
    IniciarSesion,
    RestablecerClavePorAdministrador,
)
from core.errores import ValidacionNegocio

from .conftest import CLAVE, crear_usuario

pytestmark = pytest.mark.django_db


def _datos(username="jperez", rol="OFICINA"):
    return DatosNuevoUsuario(username, "Juan", "Pérez", rol, "Compras")


def _crear(administrador, publicador, **kwargs):
    return CrearUsuario(administrador, _datos(**kwargs), publicador=publicador).ejecutar()


def _iniciar(username, clave, publicador, reloj):
    return IniciarSesion(
        None, DatosInicioSesion(username, clave), publicador=publicador, reloj=reloj
    ).ejecutar()


# --- CU-01.2 --------------------------------------------------------------------------------


def test_hu01_ca2_1_el_administrador_registra_un_usuario_activo_que_puede_iniciar_sesion(
    administrador, publicador, reloj, eventos
):
    resultado = _crear(administrador, publicador, username="JPerez")

    usuario = resultado.usuario
    assert usuario.username == "jperez"
    assert usuario.is_active
    assert usuario.rol.nombre == "OFICINA"
    assert usuario.debe_cambiar_clave
    assert usuario.password != resultado.clave_temporal  # cifrada (RNF10)
    assert _iniciar("jperez", resultado.clave_temporal, publicador, reloj).pk == usuario.pk
    creado = eventos[0]
    assert (creado.nombre, creado.accion, creado.usuario_id) == (
        "UsuarioCreado",
        "CREAR",
        administrador.pk,
    )
    assert resultado.clave_temporal not in str(creado)


def test_hu01_ca2_2_un_nombre_de_usuario_repetido_se_impide_aunque_cambien_las_mayusculas(
    administrador, publicador
):
    _crear(administrador, publicador, username="jperez")

    with pytest.raises(ValidacionNegocio, match="ya está registrado"):
        _crear(administrador, publicador, username="JPerez")


def test_hu01_ca2_1_un_perfil_que_no_existe_se_rechaza(administrador, publicador):
    with pytest.raises(ValidacionNegocio, match="perfil"):
        _crear(administrador, publicador, rol="SUPERVISOR")


def test_hu01_ca2_3_desactivar_impide_ingresar_pero_conserva_al_usuario(
    administrador, oficina, publicador, reloj, eventos
):
    DesactivarUsuario(administrador, oficina.pk, publicador=publicador).ejecutar()

    oficina.refresh_from_db()
    assert not oficina.is_active
    assert Usuario.objects.filter(pk=oficina.pk).exists()
    with pytest.raises(ValidacionNegocio, match="desactivada"):
        _iniciar("oficina1", CLAVE, publicador, reloj)
    assert (eventos[0].nombre, eventos[0].accion) == ("UsuarioDesactivado", "DESACTIVAR")


def test_hu01_ca2_3_un_usuario_desactivado_se_puede_activar_de_nuevo(
    administrador, oficina, publicador, reloj
):
    DesactivarUsuario(administrador, oficina.pk, publicador=publicador).ejecutar()
    ActivarUsuario(administrador, oficina.pk, publicador=publicador).ejecutar()

    assert _iniciar("oficina1", CLAVE, publicador, reloj).pk == oficina.pk


def test_hu01_ca2_5_el_unico_administrador_activo_no_se_puede_desactivar(administrador, publicador):
    with pytest.raises(ValidacionNegocio, match="único Administrador"):
        DesactivarUsuario(administrador, administrador.pk, publicador=publicador).ejecutar()

    administrador.refresh_from_db()
    assert administrador.is_active


def test_hu01_ca2_5_el_unico_administrador_activo_no_puede_cambiar_de_perfil(
    administrador, publicador
):
    cambios = DatosEdicionUsuario(administrador.pk, {"rol": "OFICINA"})

    with pytest.raises(ValidacionNegocio, match="único Administrador"):
        EditarUsuario(administrador, cambios, publicador=publicador).ejecutar()


def test_hu01_ca2_5_con_otro_administrador_activo_si_se_puede_desactivar(administrador, publicador):
    otro = crear_usuario("admin2", "ADMINISTRADOR")

    DesactivarUsuario(otro, administrador.pk, publicador=publicador).ejecutar()

    administrador.refresh_from_db()
    assert not administrador.is_active


def test_editar_cambia_solo_lo_permitido_y_deja_los_valores_anterior_y_nuevo_en_el_evento(
    administrador, oficina, publicador, eventos
):
    cambios = DatosEdicionUsuario(oficina.pk, {"cargo": "Jefe de compras", "rol": "UNIDAD_MINERA"})

    usuario = EditarUsuario(administrador, cambios, publicador=publicador).ejecutar()

    assert (usuario.cargo, usuario.rol.nombre, usuario.username) == (
        "Jefe de compras",
        "UNIDAD_MINERA",
        "oficina1",
    )
    assert eventos[0].valores_anteriores == {"cargo": None, "rol": "OFICINA"}
    assert eventos[0].valores_nuevos == {"cargo": "Jefe de compras", "rol": "UNIDAD_MINERA"}


# --- CU-01.3 --------------------------------------------------------------------------------


def test_hu01_ca3_4_restablecer_genera_una_clave_temporal_y_exige_cambiarla(
    administrador, oficina, publicador, reloj, eventos
):
    oficina.intentos_fallidos = 5
    oficina.bloqueado_hasta = reloj.ahora()
    oficina.save()

    resultado = RestablecerClavePorAdministrador(
        administrador, oficina.pk, publicador=publicador
    ).ejecutar()

    oficina.refresh_from_db()
    assert oficina.debe_cambiar_clave
    assert (oficina.intentos_fallidos, oficina.bloqueado_hasta) == (0, None)
    assert oficina.check_password(resultado.clave_temporal)
    assert not oficina.check_password(CLAVE)  # la anterior ya no sirve ni se muestra
    assert eventos[0].nombre == "ClaveRestablecida"
    assert resultado.clave_temporal not in str(eventos[0])


def test_hu01_ca3_4_al_cambiar_la_clave_temporal_ya_no_se_pide_cambiarla(
    administrador, oficina, publicador
):
    temporal = RestablecerClavePorAdministrador(administrador, oficina.pk, publicador=publicador)
    clave_temporal = temporal.ejecutar().clave_temporal
    oficina.refresh_from_db()

    usuario = CambiarClave(
        oficina, DatosCambioClave(clave_temporal, "Nueva-clave-456"), publicador=publicador
    ).ejecutar()

    assert not usuario.debe_cambiar_clave
    assert usuario.check_password("Nueva-clave-456")


def test_rnf10_una_clave_corta_o_comun_no_se_acepta(oficina, publicador):
    with pytest.raises(ValidacionNegocio) as error:
        CambiarClave(oficina, DatosCambioClave(CLAVE, "123"), publicador=publicador).ejecutar()

    assert error.value.campo == "clave_nueva"


def test_cambiar_la_clave_exige_la_actual_correcta(oficina, publicador):
    with pytest.raises(ValidacionNegocio) as error:
        CambiarClave(
            oficina, DatosCambioClave("incorrecta", "Nueva-clave-456"), publicador=publicador
        ).ejecutar()

    assert error.value.campo == "clave_actual"


def test_la_clave_nueva_no_puede_ser_igual_a_la_actual(oficina, publicador):
    with pytest.raises(ValidacionNegocio, match="distinta"):
        CambiarClave(oficina, DatosCambioClave(CLAVE, CLAVE), publicador=publicador).ejecutar()
