import uuid
from datetime import UTC, date, datetime
from decimal import Decimal

import pytest

from apps.catalogos.models import UnidadMedida


@pytest.fixture
def unidad(db):
    return UnidadMedida.objects.order_by("id").first()


@pytest.fixture
def pedido_nuevo(unidad):
    """Lo que entrega el serializer a `registrar_pedido`, con el reloj en el 18/12/2026."""

    def _armar(**cambios):
        datos_del_pedido = {
            "uuid_cliente": uuid.uuid4(),
            "tipo": "REGULAR",
            "fecha_necesaria": date(2026, 12, 19),
            "fecha_hora_dispositivo": datetime(2026, 12, 18, 14, 0, tzinfo=UTC),
            "items": [
                {"descripcion": "Manguera 1/2", "cantidad": Decimal("3"), "unidad_medida": unidad}
            ],
        }
        datos_del_pedido.update(cambios)
        return datos_del_pedido

    return _armar
