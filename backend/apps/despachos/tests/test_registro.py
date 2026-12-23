from datetime import timedelta
from decimal import Decimal

import pytest

from apps.atencion.tests.factories import PedidoFactory
from apps.despachos.services import consultas, salida
from common.excepciones import (
    ConflictoVersion,
    SinPermiso,
    TransicionNoPermitida,
    ValidacionNegocio,
)

from .conftest import SALIDA


def test_hu05_ca2_1_el_despacho_nace_en_transito_con_su_codigo_y_despacha_los_items(
    despachar, item, eventos
):
    """CA2.1: código DES-AAAA-NNNNN, estado EN_TRANSITO, ítems DESPACHADO y aviso a la sede."""
    despacho = despachar([(item, "10")], numero_bultos=3)

    item.refresh_from_db()
    assert despacho.codigo == "DES-2026-00001"
    assert despacho.estado == "EN_TRANSITO"
    assert item.estado == "DESPACHADO"
    assert item.historial.last().despacho_id == despacho.pk
    registrado = next(evento for evento in eventos if evento.nombre == "DespachoRegistrado")
    assert registrado.para_avisar["sede_que_recibe"] == "UNIDAD_MINERA"
    assert registrado.para_avisar["despacho_id"] == despacho.pk


def test_hu05_ca2_2_sin_conductor_se_toma_el_habitual_y_puede_cambiarse(despachar, item, chofer):
    """CA2.2: el conductor habitual, o el que se elija solo para este viaje."""
    despacho = despachar([(item, "10")])

    assert despacho.chofer == chofer


def test_hu05_ca2_3_al_enviar_menos_la_linea_se_divide(despachar, item):
    """CA2.3 (RN23): 6 DESPACHADO y 4 en almacén, ligados al original."""
    despacho = despachar([(item, "6")])

    item.refresh_from_db()
    saldo = item.derivados.get()
    assert (item.cantidad, item.estado) == (Decimal("6"), "DESPACHADO")
    assert (saldo.cantidad, saldo.estado) == (Decimal("4"), "EN_ALMACEN")
    assert saldo.tipo_origen == "DIVISION_DESPACHO"
    detalle = despacho.detalles.get()
    assert consultas.calcular_cantidad_disponible(detalle) == Decimal("10")


@pytest.mark.parametrize("cantidad", ["0", "11", "-1"])
def test_hu05_ca2_4_no_se_envia_cero_ni_mas_de_lo_que_hay(despachar, item, cantidad):
    """CA2.4: la cantidad enviada no pasa de la de la línea."""
    with pytest.raises(ValidacionNegocio):
        despachar([(item, cantidad)])


def test_hu05_ca2_5_cada_pedido_recalcula_su_estado_por_separado(despachar, crear_item):
    """CA2.5: uno queda DESPACHADO y el otro DESPACHO_PARCIAL."""
    completo = crear_item("2")
    a_medias = crear_item("5", pedido=PedidoFactory())
    crear_item("1", pedido=a_medias.pedido)

    despachar([(completo, "2"), (a_medias, "5")])

    completo.pedido.refresh_from_db()
    a_medias.pedido.refresh_from_db()
    assert completo.pedido.estado == "DESPACHADO"
    assert a_medias.pedido.estado == "DESPACHO_PARCIAL"


def test_hu05_ca2_6_la_unidad_minera_solo_despacha_hacia_la_oficina(despachar, orden, mina):
    """CA2.6: la mina envía a la oficina, no a la mina."""
    with pytest.raises(SinPermiso):
        despachar(equipos=[orden], autor=mina)

    despacho = despachar(equipos=[orden], autor=mina, sentido="HACIA_OFICINA")

    assert despacho.sentido == "HACIA_OFICINA"


def test_hu05_ca2_7_un_viaje_sin_carga_exige_el_motivo(despachar):
    """CA2.7: sin ítems ni equipos, se dice por qué viaja."""
    with pytest.raises(ValidacionNegocio):
        despachar()

    despacho = despachar(motivo_sin_carga="Recoge material en Cerro")

    assert despacho.motivo_sin_carga == "Recoge material en Cerro"
    assert despacho.detalles.count() == 0


def test_hu05_ca2_8_la_salida_se_ajusta_en_transito_y_queda_auditada(
    despachar, item, oficina, eventos, publicador, reloj
):
    """CA2.8: cambia la fecha y hora de salida antes de la primera recepción."""
    despacho = despachar([(item, "10")])
    nueva = SALIDA + timedelta(hours=2)

    salida.ajustar_salida(
        despacho, nueva, oficina, version=despacho.version, publicador=publicador, reloj=reloj
    )

    despacho.refresh_from_db()
    assert despacho.fecha_hora_salida == nueva
    assert eventos[-1].nombre == "SalidaAjustada"


def test_hu05_ca2_8_con_una_recepcion_la_salida_ya_no_cambia(
    despachar, recibir, crear_item, oficina, publicador, reloj
):
    """CA2.8: con algo recibido, 409."""
    despacho = despachar([(crear_item("1"), "1"), (crear_item("1"), "1")])
    primero = despacho.detalles.first()
    recibir(despacho, [(primero, "1")])

    with pytest.raises(TransicionNoPermitida):
        salida.ajustar_salida(
            despacho, SALIDA, oficina, version=despacho.version, publicador=publicador, reloj=reloj
        )


def test_hu05_ca2_8_rn22_con_una_version_vieja_responde_409(
    despachar, item, oficina, publicador, reloj
):
    """RN22: otro cambió el despacho."""
    despacho = despachar([(item, "10")])

    with pytest.raises(ConflictoVersion):
        salida.ajustar_salida(
            despacho, SALIDA, oficina, version=99, publicador=publicador, reloj=reloj
        )


def test_rn23_un_item_que_no_esta_en_almacen_no_se_despacha(despachar, crear_item):
    """D03 §8.1: solo lo que está EN_ALMACEN viaja."""
    por_comprar = crear_item("2", estado="POR_COMPRAR")

    with pytest.raises(TransicionNoPermitida):
        despachar([(por_comprar, "2")])


def test_hu05_ca2_1_los_items_solo_viajan_hacia_la_unidad_minera(despachar, item):
    """D03 §8.1: un ítem de almacén no viaja hacia la oficina."""
    with pytest.raises(ValidacionNegocio):
        despachar([(item, "1")], sentido="HACIA_OFICINA")


def test_hu07_ca4_1_el_equipo_reportado_viaja_a_la_oficina(despachar, orden):
    """CA4.1: REPORTADO → EN_TRASLADO_A_OFICINA."""
    despacho = despachar(equipos=[orden], sentido="HACIA_OFICINA")

    orden.refresh_from_db()
    assert orden.estado == "EN_TRASLADO_A_OFICINA"
    assert orden.historial.order_by("id").last().despacho_id == despacho.pk


def test_hu07_ca4_3_el_equipo_en_almacen_viaja_a_la_unidad_minera(despachar, orden_en_almacen):
    """CA4.3: EN_ALMACEN → EN_TRASLADO_A_MINA."""
    despachar(equipos=[orden_en_almacen])

    orden_en_almacen.refresh_from_db()
    assert orden_en_almacen.estado == "EN_TRASLADO_A_MINA"


def test_hu07_ca4_5_un_equipo_en_otra_etapa_no_viaja(despachar, orden, orden_en_almacen):
    """CA4.5: el sentido tiene que coincidir con la etapa del equipo; si no, 409."""
    with pytest.raises(TransicionNoPermitida):
        despachar(equipos=[orden_en_almacen], sentido="HACIA_OFICINA")
