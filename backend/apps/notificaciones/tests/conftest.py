"""Las operaciones se provocan por sus rutas: `notificaciones` no depende de otras apps, ni en sus
pruebas (D08 §4.1)."""

import uuid
from datetime import timedelta

import pytest
from django.contrib.auth import get_user_model
from django.utils import timezone

from apps.notificaciones.models import Notificacion


@pytest.fixture
def otra_de_oficina(oficina):
    return get_user_model().objects.create_user(
        "oficina2", "clave-de-prueba-1", nombres="Fran", apellidos="Soto", rol=oficina.rol
    )


@pytest.fixture
def tercera_de_oficina(oficina):
    return get_user_model().objects.create_user(
        "oficina3", "clave-de-prueba-1", nombres="Luis", apellidos="Huamán", rol=oficina.rol
    )


@pytest.fixture
def registrar_pedido(api_como):
    """Registra un pedido por la API y devuelve su respuesta."""

    def _registrar(autor, **cambios) -> dict:
        cliente = api_como(autor)
        unidad = cliente.get("/api/v1/catalogos/unidades-medida/").data["results"][0]
        cuerpo = {
            "uuid_cliente": str(uuid.uuid4()),
            "tipo": "REGULAR",
            "fecha_necesaria": (timezone.localdate() + timedelta(days=1)).isoformat(),
            "fecha_hora_dispositivo": timezone.now().isoformat(),
            "items": [
                {"descripcion": "Disco de corte", "cantidad": "3", "unidad_medida": unidad["id"]}
            ],
        }
        cuerpo.update(cambios)
        respuesta = cliente.post("/api/v1/pedidos/", cuerpo, format="json")
        assert respuesta.status_code == 201, respuesta.data
        return respuesta.data

    return _registrar


@pytest.fixture
def decidir(api_como):
    """La oficina decide un ítem por la API (CU-04.1)."""

    def _decidir(autor, pedido: dict, **decision) -> None:
        item = pedido["items"][0]
        version = decision.pop("version", item["version"])
        respuesta = api_como(autor).post(
            f"/api/v1/items/{item['id']}/decidir/",
            {**decision, "version": version},
            format="json",
        )
        assert respuesta.status_code == 200, respuesta.data

    return _decidir


def listar_avisos(usuario, **filtros) -> list:
    return list(Notificacion.objects.filter(usuario_destino=usuario, **filtros).order_by("id"))
