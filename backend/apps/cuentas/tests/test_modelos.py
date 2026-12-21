"""F1 de M01: la tabla de usuarios y perfiles protege sus datos por sí sola (D07, ADR-18).

Las reglas de los casos de uso (registrar, desactivar, bloquear) se prueban en la F2.
"""

import pytest
from django.db import IntegrityError, transaction

from apps.cuentas.models import Rol, Usuario

pytestmark = pytest.mark.django_db


@pytest.fixture
def rol_oficina() -> Rol:
    return Rol.objects.get(nombre=Rol.Nombre.OFICINA)


def test_rf02_la_instalacion_trae_solo_los_tres_perfiles():
    nombres_de_perfil = list(Rol.objects.values_list("nombre", flat=True))

    assert nombres_de_perfil == ["UNIDAD_MINERA", "OFICINA", "ADMINISTRADOR"]


def test_rf02_la_base_rechaza_un_perfil_que_no_existe():
    with pytest.raises(IntegrityError), transaction.atomic():
        Rol.objects.create(nombre="SUPERVISOR")


def test_hu01_ca2_2_la_base_impide_dos_usuarios_con_el_mismo_nombre(rol_oficina):
    """CA2.2. Dado un nombre de usuario ya registrado, cuando se intenta registrar otro usuario con
    él,
    entonces el sistema lo impide.
    """

    Usuario.objects.create_user("jperez", "clave-segura-1", "Juan", "Pérez", rol_oficina)

    with pytest.raises(IntegrityError), transaction.atomic():
        Usuario.objects.create_user("JPerez", "clave-segura-2", "José", "Pérez", rol_oficina)


def test_el_nombre_de_usuario_se_guarda_en_minusculas_y_la_clave_cifrada(rol_oficina):
    usuario = Usuario.objects.create_user(
        "  MRamos ", "clave-segura-1", "María", "Ramos", rol_oficina
    )

    assert usuario.username == "mramos"
    assert usuario.password != "clave-segura-1"
    assert usuario.check_password("clave-segura-1")


def test_un_usuario_nuevo_queda_activo_sin_intentos_ni_bloqueo(rol_oficina):
    usuario = Usuario.objects.create_user("lrojas", "clave-segura-1", "Luis", "Rojas", rol_oficina)
    usuario.refresh_from_db()

    assert usuario.is_active is True
    assert usuario.intentos_fallidos == 0
    assert usuario.bloqueado_hasta is None
    assert usuario.debe_cambiar_clave is False
    assert usuario.date_joined is not None  # lo pone la base con now()


def test_rnf22_los_intentos_fallidos_no_pueden_ser_negativos(rol_oficina):
    with pytest.raises(IntegrityError), transaction.atomic():
        Usuario.objects.create_user(
            "negativo", "clave-segura-1", "Ana", "Soto", rol_oficina, intentos_fallidos=-1
        )


def test_el_primer_administrador_recibe_el_perfil_administrador():
    administrador = Usuario.objects.create_superuser("admin", "clave-segura-1", "Ada", "Admin")

    assert administrador.tiene_perfil(Rol.Nombre.ADMINISTRADOR)
    assert administrador.is_staff is True
