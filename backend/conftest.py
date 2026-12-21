"""Piezas de prueba que comparten todas las apps: clientes de la API, usuarios por perfil, reloj
fijo y eventos publicados. Lo que solo usa una app va en el `conftest.py` de su carpeta `tests/`.
"""

from datetime import UTC, datetime

import pytest
from rest_framework.test import APIClient

from apps.cuentas.models import Rol
from apps.cuentas.tests.factories import RolFactory, UsuarioFactory
from common.eventos import PublicadorEventos
from common.reloj import RelojFijo


@pytest.fixture
def api():
    """Cliente de la API sin sesión."""
    return APIClient()


@pytest.fixture
def api_como():
    """Cliente de la API con la sesión ya iniciada por el usuario dado."""

    def _autenticar(usuario):
        cliente = APIClient()
        cliente.force_login(usuario)
        return cliente

    return _autenticar


@pytest.fixture
def administrador(db):
    return UsuarioFactory(username="admin", rol=RolFactory(nombre=Rol.ADMINISTRADOR))


@pytest.fixture
def oficina(db):
    return UsuarioFactory(username="oficina1", rol=RolFactory(nombre=Rol.OFICINA))


@pytest.fixture
def mina(db):
    return UsuarioFactory(username="mina1", rol=RolFactory(nombre=Rol.UNIDAD_MINERA))


@pytest.fixture
def reloj():
    return RelojFijo(datetime(2026, 12, 18, 10, 0, tzinfo=UTC))


@pytest.fixture
def eventos():
    return []


@pytest.fixture
def publicador(eventos):
    publicador = PublicadorEventos()
    publicador.suscribir(eventos.append)
    return publicador
