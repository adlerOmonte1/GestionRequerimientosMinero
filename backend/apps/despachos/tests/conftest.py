from datetime import UTC, date, datetime
from decimal import Decimal

import pytest

from apps.atencion.tests.factories import ItemEnAlmacenFactory
from apps.catalogos.tests.factories import ChoferFactory, VehiculoFactory
from apps.despachos.services import recepcion, registro
from apps.mantenimiento.services import ordenes
from apps.mantenimiento.tests.factories import EquipoFactory

SALIDA = datetime(2026, 12, 19, 10, 0, tzinfo=UTC)


@pytest.fixture
def chofer(db):
    return ChoferFactory(
        nombres="Marco", apellidos="Espinoza", dni="12345678", telefono="962509881"
    )


@pytest.fixture
def vehiculo(chofer):
    return VehiculoFactory(placa="VQX903", chofer_habitual=chofer)


@pytest.fixture
def crear_item(db):
    def _crear(cantidad="10", **cambios):
        return ItemEnAlmacenFactory(cantidad=Decimal(cantidad), **cambios)

    return _crear


@pytest.fixture
def item(crear_item):
    return crear_item("10", descripcion="Fierro corrugado")


@pytest.fixture
def crear_orden(mina, reloj, publicador):
    """Una falla reportada: el equipo espera en la unidad minera (estado REPORTADO)."""

    def _crear():
        falla = {
            "equipo": EquipoFactory(usuario_creacion=mina),
            "falla_observada": "No arranca",
            "fecha_falla": date(2026, 12, 18),
            "detiene_operacion": True,
        }
        return ordenes.reportar_falla(falla, mina, publicador=publicador, reloj=reloj)

    return _crear


@pytest.fixture
def orden(crear_orden):
    return crear_orden()


@pytest.fixture
def orden_en_almacen(orden, oficina, reloj, publicador):
    """El equipo ya pasó por la oficina y está listo para volver a la mina."""
    for evento in ("despachar", "recibir"):
        ordenes.aplicar_evento_de_despacho(
            orden, evento, oficina, despacho_id=None, publicador=publicador, reloj=reloj
        )
    orden.refresh_from_db()
    ordenes.cambiar_etapa(
        orden,
        {"evento": "no_requiere_taller", "comentario": "Se cambió el cable"},
        oficina,
        version=orden.version,
        publicador=publicador,
        reloj=reloj,
    )
    orden.refresh_from_db()
    return orden


@pytest.fixture
def datos_de_despacho(vehiculo):
    """Lo que entrega el serializer a `registrar_despacho`. `items`: [(item, '6')]."""

    def _armar(items=(), equipos=(), **cambios):
        cuerpo = {
            "sentido": "HACIA_MINA",
            "vehiculo": vehiculo,
            "fecha_hora_salida": SALIDA,
            "items": [
                {"pedido_item_id": fila.pk, "cantidad_enviada": Decimal(cantidad)}
                for fila, cantidad in items
            ],
            "equipos": list(equipos),
        }
        cuerpo.update(cambios)
        return cuerpo

    return _armar


@pytest.fixture
def despachar(datos_de_despacho, oficina, reloj, publicador):
    def _despachar(items=(), equipos=(), autor=None, **cambios):
        return registro.registrar_despacho(
            datos_de_despacho(items, equipos, **cambios),
            autor or oficina,
            publicador=publicador,
            reloj=reloj,
        )

    return _despachar


@pytest.fixture
def recibir(mina, reloj, publicador):
    """`lineas`: [(detalle, '7', 'FALTANTE', comentario)]; sin ellas, todo conforme (CA1.2)."""

    def _recibir(despacho, lineas=None, autor=None):
        if lineas is None:
            lineas = [(detalle, detalle.cantidad_enviada) for detalle in despacho.detalles.all()]
        cuerpo = [_linea(*fila) for fila in lineas]
        recepcion.confirmar_recepcion(
            despacho,
            cuerpo,
            autor or mina,
            version=despacho.version,
            publicador=publicador,
            reloj=reloj,
        )
        despacho.refresh_from_db()
        return despacho

    return _recibir


def _linea(detalle, cantidad, estado="CONFORME", comentario=None) -> dict:
    return {
        "detalle": detalle.pk,
        "cantidad_recibida": Decimal(cantidad),
        "estado_recepcion": estado,
        "comentario": comentario,
    }
