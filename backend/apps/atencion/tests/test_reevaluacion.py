"""Revertir, reevaluar y reactivar · HU04 · CU-04.1, CU-04.5 y CU-04.6."""

from datetime import date

import pytest
from django.core.management import call_command

from apps.atencion.services import reevaluacion
from apps.pedidos.models import Pedido, PedidoItem
from apps.pedidos.repositories import ItemRepositorio
from apps.pedidos.tests.factories import PedidoFactory, PedidoItemFactory
from common.excepciones import TransicionNoPermitida, ValidacionNegocio

pytestmark = pytest.mark.django_db


@pytest.fixture
def revertir(oficina, publicador, reloj):
    def _revertir(item, comentario="Me equivoqué de ítem"):
        return reevaluacion.revertir_decision(
            item, comentario, oficina, version=item.version, publicador=publicador, reloj=reloj
        )

    return _revertir


@pytest.fixture
def reevaluar(oficina, publicador, reloj):
    def _reevaluar(item, comentario="Ya hay presupuesto"):
        return reevaluacion.reevaluar_no_enviado(
            item, comentario, oficina, version=item.version, publicador=publicador, reloj=reloj
        )

    return _reevaluar


def item_no_enviado(**campos):
    motivo = ItemRepositorio.motivos_de_no_envio().first()
    return PedidoItemFactory(estado=PedidoItem.NO_ENVIADO, motivo_no_envio=motivo, **campos)


def item_postergado(fecha_prevista):
    return PedidoItemFactory(
        estado=PedidoItem.POSTERGADO,
        motivo_postergacion="Llega el lunes",
        fecha_prevista=fecha_prevista,
    )


def test_hu04_ca1_7_revertir_vuelve_a_registrado_y_guarda_la_decision(item_por_comprar, revertir):
    """CA1.7. Dado un ítem POR_COMPRAR decidido por error, cuando se revierte con comentario,
    entonces vuelve a REGISTRADO y la decisión queda en el historial (RN25)."""
    revertido = revertir(item_por_comprar)

    fila = revertido.historial.get()
    assert revertido.estado == PedidoItem.REGISTRADO
    assert (fila.estado_anterior, fila.evento) == (PedidoItem.POR_COMPRAR, "revertir")
    assert fila.comentario == "Me equivoqué de ítem"
    assert not revertido.asignaciones.filter(fecha_retiro__isnull=True).exists()


def test_hu04_ca1_7_revertir_exige_un_comentario(item_por_comprar, revertir):
    """CA1.7. Sin comentario no se revierte."""
    with pytest.raises(ValidacionNegocio) as rechazo:
        revertir(item_por_comprar, "  ")

    assert rechazo.value.campo == "comentario"


def test_hu04_ca6_4_revierte_una_postergacion_y_limpia_la_fecha(revertir):
    """CA6.4. Dado un ítem POSTERGADO, cuando se atiende antes, entonces se revierte."""
    revertido = revertir(item_postergado(date(2026, 12, 30)), "Lo pidieron para hoy")

    assert (revertido.estado, revertido.fecha_prevista) == (PedidoItem.REGISTRADO, None)


def test_hu04_ca5_3_reevaluar_vuelve_a_registrado(reevaluar, eventos):
    """CA5.3. Dado un ítem NO_ENVIADO, cuando se reevalúa con comentario, entonces vuelve a
    REGISTRADO."""
    reevaluado = reevaluar(item_no_enviado())

    assert (reevaluado.estado, reevaluado.motivo_no_envio) == (PedidoItem.REGISTRADO, None)
    assert eventos[-1].nombre == "ItemReevaluado"


def test_hu04_ca5_4_reevaluar_reabre_el_pedido_cerrado(reevaluar):
    """CA5.4. Dado un ítem NO_ENVIADO de un pedido CERRADO, cuando se reevalúa, entonces el
    pedido se reabre."""
    pedido = PedidoFactory(estado=Pedido.CERRADO, fecha_cierre="2026-12-17T12:00Z")

    reevaluar(item_no_enviado(pedido=pedido))

    pedido.refresh_from_db()
    assert pedido.estado != Pedido.CERRADO
    assert pedido.fecha_cierre is None


def test_hu04_ca5_5_reevaluar_exige_el_comentario(reevaluar):
    """CA5.5. Sin comentario no se reevalúa."""
    with pytest.raises(ValidacionNegocio):
        reevaluar(item_no_enviado(), "")


def test_hu04_ca5_3_solo_se_reevalua_lo_no_enviado(item_por_comprar, reevaluar):
    """CA5.3. Reevaluar es solo para un ítem NO_ENVIADO."""
    with pytest.raises(TransicionNoPermitida):
        reevaluar(item_por_comprar)


def test_hu04_ca6_3_reactiva_los_postergados_cuya_fecha_llego(publicador, eventos, reloj):
    """CA6.3. Dado un POSTERGADO cuya fecha llegó, entonces vuelve a REGISTRADO; el que aún no,
    se queda."""
    de_hoy = item_postergado(date(2026, 12, 18))
    de_manana = item_postergado(date(2026, 12, 19))

    reactivados = reevaluacion.reactivar_postergados(publicador=publicador, reloj=reloj)

    de_hoy.refresh_from_db()
    de_manana.refresh_from_db()
    assert reactivados == 1
    assert (de_hoy.estado, de_manana.estado) == (PedidoItem.REGISTRADO, PedidoItem.POSTERGADO)
    assert de_hoy.historial.get().usuario is None
    assert eventos[-1].usuario_id is None


def test_hu04_ca6_3_la_tarea_programada_reactiva(capsys):
    """CA6.3. El comando que corre cron hace la reactivación."""
    item = item_postergado(date(2026, 12, 1))

    call_command("reactivar_postergados")

    item.refresh_from_db()
    assert item.estado == PedidoItem.REGISTRADO
    assert "1" in capsys.readouterr().out


def test_hu04_ca6_3_un_sustituto_postergado_vuelve_a_registrado_sin_el_sustituto(publicador, reloj):
    """CA6.3. Dado un ítem postergado que tenía un sustituto, cuando llega su fecha, entonces
    vuelve a REGISTRADO y el sustituto queda solo en el historial."""
    item = item_postergado(date(2026, 12, 18))
    item.descripcion_reemplazo = "Tubo HDPE 2 pulgadas"
    item.save(update_fields=["descripcion_reemplazo"])

    reactivados = reevaluacion.reactivar_postergados(publicador=publicador, reloj=reloj)

    item.refresh_from_db()
    assert reactivados == 1
    assert (item.estado, item.descripcion_reemplazo) == (PedidoItem.REGISTRADO, None)
