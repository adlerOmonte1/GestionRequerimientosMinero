"""Piezas comunes de las pruebas de cuentas: usuarios por perfil, reloj falso y eventos."""

import datetime as dt

import pytest
from rest_framework.test import APIClient

from apps.cuentas.models import Rol, Usuario
from common.eventos import PublicadorEventos

CLAVE = "Clave-segura-123"


class RelojFalso:
    """Reloj que se mueve a mano, para probar el bloqueo de 30 minutos sin esperar."""

    def __init__(self):
        self._ahora = dt.datetime(2026, 12, 18, 10, 0, tzinfo=dt.UTC)

    def ahora(self):
        return self._ahora

    def avanzar(self, minutos):
        self._ahora += dt.timedelta(minutes=minutos)


def crear_usuario(username, perfil, **campos):
    rol = Rol.objects.get(nombre=perfil)
    return Usuario.objects.create_user(username, CLAVE, "Nombre", "Apellido", rol, **campos)


@pytest.fixture
def reloj():
    return RelojFalso()


@pytest.fixture
def eventos():
    return []


@pytest.fixture
def publicador(eventos):
    publicador = PublicadorEventos()
    publicador.suscribir(eventos.append)
    return publicador


@pytest.fixture
def administrador(db):
    return crear_usuario("admin", Rol.Nombre.ADMINISTRADOR)


@pytest.fixture
def oficina(db):
    return crear_usuario("oficina1", Rol.Nombre.OFICINA)


@pytest.fixture
def mina(db):
    return crear_usuario("mina1", Rol.Nombre.UNIDAD_MINERA)


@pytest.fixture
def cliente():
    return APIClient()


@pytest.fixture
def cliente_de():
    """Cliente de la API con la sesión ya iniciada por el usuario dado."""

    def _cliente(usuario):
        cliente = APIClient()
        cliente.force_login(usuario)
        return cliente

    return _cliente
