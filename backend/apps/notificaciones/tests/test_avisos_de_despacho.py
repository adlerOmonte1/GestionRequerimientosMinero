"""Avisos del despacho y del faltante · HU05 CA2.1 · HU06 CA2.1 · HU08 CA1.1."""

import pytest

from apps.notificaciones.services.mensajes import armar_aviso
from common.eventos import EventoDominio


def evento(nombre, **hechos):
    para_avisar = {
        "despacho_id": 1,
        "placa": "VQX903",
        "autor_nombre": "Milagros Vásquez",
        "sede_que_recibe": "UNIDAD_MINERA",
        "sede_que_envia": "OFICINA",
        **hechos,
    }
    return EventoDominio(
        nombre=nombre,
        accion="CREAR",
        entidad="despacho",
        entidad_id=1,
        codigo_entidad="DES-2026-00001",
        motivo="Duplicado",
        para_avisar=para_avisar,
    )


def test_hu05_ca2_1_el_despacho_avisa_a_la_sede_de_destino():
    """CA2.1."""
    aviso = armar_aviso(evento("DespachoRegistrado", cantidad_de_items=4, cantidad_de_equipos=1))

    assert aviso.sede == "UNIDAD_MINERA"
    assert aviso.mensaje.startswith("4 ítems y 1 equipo")


def test_hu05_ca5_1_la_anulacion_avisa_a_la_sede_de_destino():
    """CU-05.5."""
    aviso = armar_aviso(evento("DespachoAnulado"))

    assert (aviso.tipo, aviso.sede) == ("DESPACHO", "UNIDAD_MINERA")


@pytest.mark.parametrize(("faltantes", "avisa"), [([], True), (["Cemento (1)"], False)])
def test_hu06_ca2_1_con_faltantes_avisa_solo_el_faltante(faltantes, avisa):
    """CA2.1: un aviso, no dos."""
    aviso = armar_aviso(evento("RecepcionConfirmada", faltantes=faltantes))

    assert (aviso is not None) is avisa


def test_hu06_ca2_1_el_faltante_llega_a_la_oficina():
    """CA2.1."""
    aviso = armar_aviso(evento("FaltanteRegistrado", faltantes=["Cemento (1)"]))

    assert (aviso.tipo, aviso.sede, aviso.mensaje) == ("FALTANTE", "OFICINA", "Cemento (1)")
