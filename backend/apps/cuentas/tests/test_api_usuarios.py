"""API de usuarios: /usuarios/ (CU-01.2 y CU-01.3), solo para el Administrador (RNF11, CA1.6)."""

import pytest

from apps.cuentas.models import Rol, Usuario

from .factories import CLAVE, RolFactory, UsuarioFactory

pytestmark = pytest.mark.django_db

USUARIOS = "/api/v1/usuarios/"
NUEVO = {
    "username": "jperez",
    "nombres": "Juan",
    "apellidos": "Pérez",
    "rol": "OFICINA",
    "cargo": "Compras",
}


def test_hu01_ca1_6_sin_sesion_responde_401(api):
    """CA1.6. Dado un usuario sin permiso sobre una función, cuando intenta acceder a ella por su
    dirección o directamente a la API, entonces el servidor rechaza la solicitud (RNF11).
    """

    assert api.get(USUARIOS).status_code == 401


@pytest.mark.parametrize("perfil", ["mina", "oficina"])
def test_hu01_ca1_6_los_otros_perfiles_reciben_403_en_todas_las_rutas(
    perfil, request, administrador, api_como
):
    """CA1.6. Dado un usuario sin permiso sobre una función, cuando intenta acceder a ella por su
    dirección o directamente a la API, entonces el servidor rechaza la solicitud (RNF11).
    """

    cliente = api_como(request.getfixturevalue(perfil))
    detalle = f"{USUARIOS}{administrador.pk}/"

    assert cliente.get(USUARIOS).status_code == 403
    assert cliente.post(USUARIOS, NUEVO, format="json").status_code == 403
    assert cliente.patch(detalle, {"cargo": "x"}, format="json").status_code == 403
    for accion in ("desactivar", "activar", "restablecer-clave"):
        respuesta = cliente.post(f"{detalle}{accion}/")
        assert respuesta.status_code == 403, accion
        assert respuesta.json()["error"] == "SinPermiso"


def test_hu01_ca2_1_crear_responde_201_con_la_clave_temporal_una_sola_vez(administrador, api_como):
    """CA2.1. Dado el Administrador en la gestión de usuarios, cuando registra un usuario con
    nombres,
    apellidos, nombre de usuario y perfil, entonces el usuario queda activo y puede iniciar sesión.
    """

    cliente = api_como(administrador)

    respuesta = cliente.post(USUARIOS, NUEVO, format="json")

    assert respuesta.status_code == 201
    cuerpo = respuesta.json()
    assert cuerpo["usuario"]["username"] == "jperez"
    assert cuerpo["usuario"]["is_active"] is True
    assert len(cuerpo["clave_temporal"]) == 12
    assert "password" not in cuerpo["usuario"]
    assert (
        "clave_temporal" not in cliente.get(USUARIOS).json()["results"][0]
    )  # el listado nunca la devuelve


def test_hu01_ca2_2_un_nombre_repetido_responde_400_con_el_campo(administrador, api_como):
    """CA2.2. Dado un nombre de usuario ya registrado, cuando se intenta registrar otro usuario con
    él,
    entonces el sistema lo impide.
    """

    cliente = api_como(administrador)
    cliente.post(USUARIOS, NUEVO, format="json")

    respuesta = cliente.post(USUARIOS, {**NUEVO, "username": "JPEREZ"}, format="json")

    assert respuesta.status_code == 400
    assert respuesta.json()["campo"] == "username"


def test_crear_con_datos_incompletos_responde_400(administrador, api_como):
    respuesta = api_como(administrador).post(USUARIOS, {"username": "x"}, format="json")

    assert respuesta.status_code == 400
    assert {"nombres", "apellidos", "rol"} <= set(respuesta.json()["campos"])


def test_el_listado_es_paginado_filtrable_y_nunca_muestra_la_contrasena(
    administrador, oficina, mina, api_como
):
    cliente = api_como(administrador)

    todos = cliente.get(USUARIOS).json()
    assert todos["count"] == 3
    assert all("password" not in usuario for usuario in todos["results"])
    assert {"id", "username", "rol", "is_active", "ultimo_acceso"} <= set(todos["results"][0])

    assert cliente.get(USUARIOS, {"rol": "OFICINA"}).json()["count"] == 1
    assert cliente.get(USUARIOS, {"q": "mina"}).json()["results"][0]["username"] == "mina1"
    mina.is_active = False
    mina.save()
    assert cliente.get(USUARIOS, {"is_active": "false"}).json()["count"] == 1


def test_hu01_ca2_3_desactivar_y_activar_por_la_api(administrador, oficina, api_como):
    """CA2.3. Dado un usuario existente, cuando el Administrador lo desactiva, entonces ya no puede
    ingresar, pero sus registros e historial se conservan.
    """

    cliente = api_como(administrador)

    assert cliente.post(f"{USUARIOS}{oficina.pk}/desactivar/").status_code == 200
    oficina.refresh_from_db()
    assert not oficina.is_active
    assert cliente.post(f"{USUARIOS}{oficina.pk}/activar/").status_code == 200
    oficina.refresh_from_db()
    assert oficina.is_active


def test_hu01_ca2_4_no_existe_la_ruta_para_eliminar_un_usuario(administrador, oficina, api_como):
    """CA2.4. Dado cualquier usuario, cuando se intenta eliminarlo, entonces el sistema solo permite
    desactivarlo (baja lógica).
    """

    respuesta = api_como(administrador).delete(f"{USUARIOS}{oficina.pk}/")

    assert respuesta.status_code == 405
    assert Usuario.objects.filter(pk=oficina.pk).exists()


def test_hu01_ca2_5_el_unico_administrador_no_se_desactiva_ni_cambia_de_perfil(
    administrador, api_como
):
    """CA2.5. Dado el único Administrador activo, cuando se intenta desactivarlo o cambiar su
    perfil,
    entonces el sistema lo impide.
    """

    cliente = api_como(administrador)
    detalle = f"{USUARIOS}{administrador.pk}/"

    assert cliente.post(f"{detalle}desactivar/").status_code == 400
    assert cliente.patch(detalle, {"rol": "OFICINA"}, format="json").status_code == 400


def test_editar_ignora_campos_que_no_se_pueden_cambiar_por_esta_ruta(
    administrador, oficina, api_como
):
    cuerpo = {
        "nombres": "Ana",
        "username": "otro",
        "is_active": False,
        "is_superuser": True,
        "password": "x",
    }

    respuesta = api_como(administrador).patch(f"{USUARIOS}{oficina.pk}/", cuerpo, format="json")

    oficina.refresh_from_db()
    assert respuesta.status_code == 200
    assert (oficina.nombres, oficina.username, oficina.is_active, oficina.is_superuser) == (
        "Ana",
        "oficina1",
        True,
        False,
    )
    assert oficina.check_password(CLAVE)


def test_un_usuario_inexistente_responde_404(administrador, api_como):
    assert api_como(administrador).post(f"{USUARIOS}99999/desactivar/").status_code == 404


def test_hu01_ca3_4_restablecer_devuelve_la_clave_temporal_y_la_anterior_deja_de_servir(
    administrador, oficina, api_como, api
):
    """CA3.4. Dado un usuario que olvidó su contraseña o está bloqueado, cuando el Administrador la
    restablece, entonces el sistema genera una contraseña temporal, exige cambiarla en el primer
    ingreso y nunca muestra la anterior.
    """

    respuesta = api_como(administrador).post(f"{USUARIOS}{oficina.pk}/restablecer-clave/")

    assert respuesta.status_code == 200
    temporal = respuesta.json()["clave_temporal"]
    assert (
        api.post(
            "/api/v1/sesion/iniciar/", {"username": "oficina1", "clave": CLAVE}, format="json"
        ).status_code
        == 400
    )
    entrada = api.post(
        "/api/v1/sesion/iniciar/", {"username": "oficina1", "clave": temporal}, format="json"
    )
    assert entrada.status_code == 200
    assert entrada.json()["debe_cambiar_clave"] is True


def test_hu01_ca2_3_el_filtro_de_activos_acepta_1_como_lo_manda_la_app(
    administrador, oficina, api_como
):
    """CA2.3. Dado un usuario desactivado, cuando se pide solo los activos con `is_active=1`,
    entonces no aparece."""
    oficina.is_active = False
    oficina.save(update_fields=["is_active"])

    respuesta = api_como(administrador).get("/api/v1/usuarios/", {"is_active": "1"})

    assert [usuario["username"] for usuario in respuesta.data["results"]] == [
        administrador.username
    ]


OPCIONES = "/api/v1/usuarios/opciones/"


def test_hu04_ca2_4_las_opciones_no_incluyen_desactivados(api_como, oficina, mina):
    """CA2.4. Dado un usuario desactivado, cuando se eligen responsables, entonces no aparece."""
    UsuarioFactory(username="baja", is_active=False, rol=RolFactory(nombre=Rol.OFICINA))

    respuesta = api_como(oficina).get(OPCIONES, {"rol": "OFICINA"})

    assert respuesta.status_code == 200
    assert [fila["id"] for fila in respuesta.data] == [oficina.pk]
    assert set(respuesta.data[0]) == {"id", "nombre", "cargo", "rol"}


@pytest.mark.parametrize("perfil", ["mina", "administrador"])
def test_hu04_ca2_4_solo_la_oficina_pide_las_opciones(api_como, request, perfil):
    """RNF11. Los demás perfiles no eligen responsables."""
    usuario = request.getfixturevalue(perfil)

    assert api_como(usuario).get(OPCIONES).status_code == 403
