from datetime import date

import pytest

from apps.mantenimiento.services import ordenes

from .factories import EquipoFactory, TallerFactory


@pytest.fixture
def crear_equipo(mina):
    """Cada equipo lo registra alguien de la unidad minera."""

    def _crear(**cambios):
        return EquipoFactory(usuario_creacion=mina, **cambios)

    return _crear


@pytest.fixture
def equipo(crear_equipo):
    return crear_equipo()


@pytest.fixture
def taller(db):
    return TallerFactory()


@pytest.fixture
def datos_de_falla(equipo):
    """Lo que entrega el serializer a `reportar_falla`, con el reloj en el 18/12/2026."""

    def _armar(**cambios):
        cuerpo = {
            "equipo": equipo,
            "falla_observada": "No arranca, hace un zumbido",
            "fecha_falla": date(2026, 12, 18),
            "detiene_operacion": True,
        }
        cuerpo.update(cambios)
        return cuerpo

    return _armar


@pytest.fixture
def orden(datos_de_falla, mina, reloj, publicador):
    return ordenes.reportar_falla(datos_de_falla(), mina, publicador=publicador, reloj=reloj)


@pytest.fixture
def llevar_a_la_oficina(oficina, reloj, publicador):
    """El traslado lo registrará el despacho (módulo 8): aquí se aplican sus dos transiciones."""

    def _llevar(orden):
        for evento in ("despachar", "recibir"):
            ordenes.aplicar_evento_de_despacho(
                orden, evento, oficina, despacho_id=None, publicador=publicador, reloj=reloj
            )
        orden.refresh_from_db()
        return orden

    return _llevar


@pytest.fixture
def orden_en_oficina(orden, llevar_a_la_oficina):
    return llevar_a_la_oficina(orden)


@pytest.fixture
def cambiar(oficina, reloj, publicador):
    def _cambiar(orden, evento, autor=None, **detalle):
        ordenes.cambiar_etapa(
            orden,
            {"evento": evento, **detalle},
            autor or oficina,
            version=orden.version,
            publicador=publicador,
            reloj=reloj,
        )
        orden.refresh_from_db()
        return orden

    return _cambiar
