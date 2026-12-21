"""Servicio de usuarios (CU-01.2 y CU-01.3): gestión de cuentas y claves, sin pasar por HTTP."""

import pytest

from apps.cuentas.models import Usuario
from apps.cuentas.services import usuarios as servicio_de_usuarios
from apps.cuentas.services.autenticacion import iniciar_sesion
from common.excepciones import ValidacionNegocio

from .factories import CLAVE, RolFactory, UsuarioFactory

pytestmark = pytest.mark.django_db


def _alta(administrador, publicador, username="jperez", rol="OFICINA"):
    usuario_nuevo = {
        "username": username,
        "nombres": "Juan",
        "apellidos": "Pérez",
        "rol": rol,
        "cargo": "Compras",
    }
    return servicio_de_usuarios.crear_usuario(usuario_nuevo, administrador, publicador=publicador)


def _iniciar(username, clave, publicador, reloj):
    return iniciar_sesion(username, clave, publicador=publicador, reloj=reloj)


# --- CU-01.2 · Gestionar usuarios y perfiles ------------------------------------------------


def test_hu01_ca2_1_el_administrador_registra_un_usuario_activo_que_puede_iniciar_sesion(
    administrador, publicador, reloj, eventos
):
    """CA2.1. Dado el Administrador en la gestión de usuarios, cuando registra un usuario con
    nombres, apellidos, nombre de usuario y perfil, entonces el usuario queda activo y puede
    iniciar sesión."""

    usuario, clave_temporal = _alta(administrador, publicador, username="JPerez")

    assert usuario.username == "jperez"
    assert usuario.is_active
    assert usuario.rol.nombre == "OFICINA"
    assert usuario.debe_cambiar_clave
    assert usuario.password != clave_temporal  # cifrada (RNF10)
    assert _iniciar("jperez", clave_temporal, publicador, reloj).pk == usuario.pk
    creado = eventos[0]
    assert (creado.nombre, creado.accion, creado.usuario_id) == (
        "UsuarioCreado",
        "CREAR",
        administrador.pk,
    )
    assert clave_temporal not in str(creado)


def test_hu01_ca2_2_un_nombre_de_usuario_repetido_se_impide_aunque_cambien_las_mayusculas(
    administrador, publicador
):
    """CA2.2. Dado un nombre de usuario ya registrado, cuando se intenta registrar otro usuario con
    él, entonces el sistema lo impide."""

    _alta(administrador, publicador, username="jperez")

    with pytest.raises(ValidacionNegocio, match="ya está registrado"):
        _alta(administrador, publicador, username="JPerez")


def test_hu01_ca2_2_un_alta_rechazada_no_deja_usuario_ni_evento(administrador, publicador, eventos):
    """CA2.2. Dado un nombre de usuario ya registrado, cuando se intenta registrar otro usuario con
    él, entonces el sistema lo impide."""

    _alta(administrador, publicador, username="jperez")
    eventos_antes = len(eventos)

    with pytest.raises(ValidacionNegocio):
        _alta(administrador, publicador, username="JPerez")

    assert Usuario.objects.filter(username="jperez").count() == 1
    assert len(eventos) == eventos_antes


def test_hu01_ca2_1_un_perfil_que_no_existe_se_rechaza(administrador, publicador):
    """CA2.1. Dado el Administrador en la gestión de usuarios, cuando registra un usuario con
    nombres, apellidos, nombre de usuario y perfil, entonces el usuario queda activo y puede
    iniciar sesión."""

    with pytest.raises(ValidacionNegocio, match="perfil"):
        _alta(administrador, publicador, rol="SUPERVISOR")


def test_hu01_ca2_3_desactivar_impide_ingresar_pero_conserva_al_usuario(
    administrador, oficina, publicador, reloj, eventos
):
    """CA2.3. Dado un usuario existente, cuando el Administrador lo desactiva, entonces ya no puede
    ingresar, pero sus registros e historial se conservan."""

    servicio_de_usuarios.desactivar_usuario(oficina, administrador, publicador=publicador)

    oficina.refresh_from_db()
    assert not oficina.is_active
    assert Usuario.objects.filter(pk=oficina.pk).exists()
    with pytest.raises(ValidacionNegocio, match="desactivada"):
        _iniciar("oficina1", CLAVE, publicador, reloj)
    assert (eventos[0].nombre, eventos[0].accion) == ("UsuarioDesactivado", "DESACTIVAR")


def test_hu01_ca2_3_un_usuario_desactivado_se_puede_activar_de_nuevo(
    administrador, oficina, publicador, reloj, eventos
):
    """CA2.3. Dado un usuario existente, cuando el Administrador lo desactiva, entonces ya no puede
    ingresar, pero sus registros e historial se conservan."""

    servicio_de_usuarios.desactivar_usuario(oficina, administrador, publicador=publicador)
    servicio_de_usuarios.activar_usuario(oficina, administrador, publicador=publicador)

    assert _iniciar("oficina1", CLAVE, publicador, reloj).pk == oficina.pk
    assert [evento.nombre for evento in eventos[:2]] == ["UsuarioDesactivado", "UsuarioActivado"]


def test_hu01_ca2_5_el_unico_administrador_activo_no_se_puede_desactivar(administrador, publicador):
    """CA2.5. Dado el único Administrador activo, cuando se intenta desactivarlo o cambiar su
    perfil, entonces el sistema lo impide."""

    with pytest.raises(ValidacionNegocio, match="único Administrador"):
        servicio_de_usuarios.desactivar_usuario(administrador, administrador, publicador=publicador)

    administrador.refresh_from_db()
    assert administrador.is_active


def test_hu01_ca2_5_el_unico_administrador_activo_no_puede_cambiar_de_perfil(
    administrador, publicador
):
    """CA2.5. Dado el único Administrador activo, cuando se intenta desactivarlo o cambiar su
    perfil, entonces el sistema lo impide."""

    with pytest.raises(ValidacionNegocio, match="único Administrador"):
        servicio_de_usuarios.actualizar_usuario(
            administrador, {"rol": "OFICINA"}, administrador, publicador=publicador
        )


def test_hu01_ca2_5_con_otro_administrador_activo_si_se_puede_desactivar(administrador, publicador):
    """CA2.5. Dado el único Administrador activo, cuando se intenta desactivarlo o cambiar su
    perfil, entonces el sistema lo impide."""

    otro = UsuarioFactory(username="admin2", rol=RolFactory(nombre="ADMINISTRADOR"))

    servicio_de_usuarios.desactivar_usuario(administrador, otro, publicador=publicador)

    administrador.refresh_from_db()
    assert not administrador.is_active


def test_editar_cambia_solo_lo_permitido_y_deja_los_valores_anterior_y_nuevo_en_el_evento(
    administrador, oficina, publicador, eventos
):
    cambios = {"cargo": "Jefe de compras", "rol": "UNIDAD_MINERA", "username": "otro-nombre"}

    usuario = servicio_de_usuarios.actualizar_usuario(
        oficina, cambios, administrador, publicador=publicador
    )

    assert (usuario.cargo, usuario.rol.nombre, usuario.username) == (
        "Jefe de compras",
        "UNIDAD_MINERA",
        "oficina1",  # el nombre de usuario no se edita
    )
    assert eventos[0].nombre == "UsuarioEditado"
    assert eventos[0].valores_anteriores == {"cargo": None, "rol": "OFICINA"}
    assert eventos[0].valores_nuevos == {"cargo": "Jefe de compras", "rol": "UNIDAD_MINERA"}


def test_editar_sin_cambios_reales_no_deja_evento(administrador, oficina, publicador, eventos):
    servicio_de_usuarios.actualizar_usuario(
        oficina, {"nombres": oficina.nombres}, administrador, publicador=publicador
    )

    assert eventos == []


# --- CU-01.3 · Recuperar la contraseña (por el Administrador) -------------------------------


def test_hu01_ca3_4_restablecer_genera_una_clave_temporal_y_exige_cambiarla(
    administrador, oficina, publicador, reloj, eventos
):
    """CA3.4. Dado un usuario que olvidó su contraseña o está bloqueado, cuando el Administrador la
    restablece, entonces el sistema genera una contraseña temporal, exige cambiarla en el primer
    ingreso y nunca muestra la anterior."""

    oficina.intentos_fallidos = 5
    oficina.bloqueado_hasta = reloj.ahora()
    oficina.save()

    clave_temporal = servicio_de_usuarios.restablecer_clave(
        oficina, administrador, publicador=publicador
    )

    oficina.refresh_from_db()
    assert oficina.debe_cambiar_clave
    assert (oficina.intentos_fallidos, oficina.bloqueado_hasta) == (0, None)
    assert oficina.check_password(clave_temporal)
    assert not oficina.check_password(CLAVE)  # la anterior ya no sirve ni se muestra
    assert eventos[0].nombre == "ClaveRestablecida"
    assert clave_temporal not in str(eventos[0])


def test_hu01_ca3_4_al_cambiar_la_clave_temporal_ya_no_se_pide_cambiarla(
    administrador, oficina, publicador
):
    """CA3.4. Dado un usuario que olvidó su contraseña o está bloqueado, cuando el Administrador la
    restablece, entonces el sistema genera una contraseña temporal, exige cambiarla en el primer
    ingreso y nunca muestra la anterior."""

    clave_temporal = servicio_de_usuarios.restablecer_clave(
        oficina, administrador, publicador=publicador
    )

    usuario = servicio_de_usuarios.cambiar_clave_propia(
        oficina, clave_temporal, "Nueva-clave-456", publicador=publicador
    )

    assert not usuario.debe_cambiar_clave
    assert usuario.check_password("Nueva-clave-456")


def test_rnf10_una_clave_corta_o_comun_no_se_acepta(oficina, publicador):
    with pytest.raises(ValidacionNegocio) as error:
        servicio_de_usuarios.cambiar_clave_propia(oficina, CLAVE, "123", publicador=publicador)

    assert error.value.campo == "clave_nueva"


def test_cambiar_la_clave_exige_la_actual_correcta(oficina, publicador):
    with pytest.raises(ValidacionNegocio) as error:
        servicio_de_usuarios.cambiar_clave_propia(
            oficina, "incorrecta", "Nueva-clave-456", publicador=publicador
        )

    assert error.value.campo == "clave_actual"


def test_la_clave_nueva_no_puede_ser_igual_a_la_actual(oficina, publicador):
    with pytest.raises(ValidacionNegocio, match="distinta"):
        servicio_de_usuarios.cambiar_clave_propia(oficina, CLAVE, CLAVE, publicador=publicador)


def test_hu09_ca1_1_el_primer_administrador_tambien_queda_auditado(db, publicador, eventos):
    """HU09 CA1.1 · Dada la creación del primer Administrador, cuando el sistema lo crea, entonces
    se publica el evento sin autor (nadie ha iniciado sesión todavía)."""
    rol = RolFactory(nombre="ADMINISTRADOR")

    administrador = servicio_de_usuarios.crear_primer_administrador(
        rol, "primero", "Ada", "Lovelace", CLAVE, publicador=publicador
    )

    (evento,) = eventos
    assert (evento.nombre, evento.accion, evento.usuario_id) == ("UsuarioCreado", "CREAR", None)
    assert evento.entidad_id == administrador.pk
    assert evento.valores_nuevos["username"] == "primero"
    assert CLAVE not in str(evento.valores_nuevos)
