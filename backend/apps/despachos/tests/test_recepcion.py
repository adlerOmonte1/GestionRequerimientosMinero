from decimal import Decimal

import pytest

from apps.despachos.services import recepcion, reposicion
from common.excepciones import (
    ConflictoVersion,
    SinPermiso,
    TransicionNoPermitida,
    ValidacionNegocio,
)


@pytest.fixture
def despacho(despachar, item):
    """10 unidades de fierro en camino a la unidad minera."""
    return despachar([(item, "10")])


@pytest.fixture
def detalle(despacho):
    return despacho.detalles.get()


def test_hu06_ca1_1_cada_item_queda_segun_como_llego(recibir, despacho, item, detalle, mina):
    """CA1.1: RECIBIDO con fecha, hora y receptor."""
    recibir(despacho)

    item.refresh_from_db()
    detalle.refresh_from_db()
    assert item.estado == "RECIBIDO"
    assert detalle.estado_recepcion == "CONFORME"
    assert detalle.usuario_recepcion == mina
    assert detalle.fecha_recepcion is not None


def test_hu06_ca1_2_todo_conforme_recibe_todos_los_items(recibir, despachar, crear_item):
    """CA1.2: en una sola acción."""
    primero, segundo = crear_item("2"), crear_item("3")
    viaje = despachar([(primero, "2"), (segundo, "3")])

    recibir(viaje)

    primero.refresh_from_db()
    segundo.refresh_from_db()
    assert (primero.estado, segundo.estado) == ("RECIBIDO", "RECIBIDO")
    assert viaje.estado == "RECIBIDO"


def test_hu06_ca1_3_lo_que_no_llego_queda_como_faltante(recibir, despacho, item, detalle, eventos):
    """CA1.3 (RN24): 7 RECIBIDO y 3 FALTANTE en una línea ligada."""
    recibir(despacho, [(detalle, "7", "FALTANTE")])

    item.refresh_from_db()
    saldo = item.derivados.get()
    assert (item.cantidad, item.estado) == (Decimal("7"), "RECIBIDO")
    assert (saldo.cantidad, saldo.estado) == (Decimal("3"), "FALTANTE")
    assert saldo.tipo_origen == "DIVISION_RECEPCION"
    assert saldo.historial.last().despacho_id == despacho.pk


def test_hu06_ca1_3_si_no_llego_nada_todo_el_item_es_faltante(recibir, despacho, item, detalle):
    """CA1.3: cantidad recibida 0, sin dividir."""
    recibir(despacho, [(detalle, "0", "FALTANTE")])

    item.refresh_from_db()
    assert item.estado == "FALTANTE"
    assert item.derivados.count() == 0


def test_hu06_ca1_4_no_se_recibe_mas_de_lo_enviado(recibir, despacho, detalle):
    """CA1.4: se sugiere registrar una observación."""
    with pytest.raises(ValidacionNegocio, match="diferente"):
        recibir(despacho, [(detalle, "11")])


@pytest.mark.parametrize("estado", ["DANADO", "DIFERENTE"])
def test_hu06_ca1_5_lo_danado_o_diferente_exige_comentario(recibir, despacho, detalle, estado):
    """CA1.5."""
    with pytest.raises(ValidacionNegocio):
        recibir(despacho, [(detalle, "10", estado)])


def test_hu06_ca1_5_con_comentario_queda_recibido_con_observacion(recibir, despacho, item, detalle):
    """CA1.1 y CA1.5."""
    recibir(despacho, [(detalle, "10", "DANADO", "Llegó doblado")])

    item.refresh_from_db()
    assert item.estado == "RECIBIDO_CON_OBSERVACION"


def test_hu06_ca1_1_faltante_con_la_cantidad_completa_no_tiene_sentido(recibir, despacho, detalle):
    """CA1.1: si es faltante, hay que decir cuánto llegó."""
    with pytest.raises(ValidacionNegocio):
        recibir(despacho, [(detalle, "10", "FALTANTE")])


def test_hu06_ca1_6_la_ultima_recepcion_completa_el_despacho_y_cierra_el_pedido(
    recibir, despacho, item
):
    """CA1.6: despacho RECIBIDO y pedido CERRADO."""
    recibir(despacho)

    item.pedido.refresh_from_db()
    assert despacho.estado == "RECIBIDO"
    assert despacho.fecha_hora_llegada is not None
    assert item.pedido.estado == "CERRADO"


def test_hu06_ca1_6_con_lineas_pendientes_sigue_en_transito(recibir, despachar, crear_item):
    """CA1.6 y CU-05.4 CA4.3: la llegada es la de la primera recepción."""
    primero = crear_item("1")
    segundo = crear_item("1", pedido=primero.pedido)
    viaje = despachar([(primero, "1"), (segundo, "1")])

    recibir(viaje, [(viaje.detalles.first(), "1")])

    primero.pedido.refresh_from_db()
    assert viaje.estado == "EN_TRANSITO"
    assert viaje.fecha_hora_llegada is not None
    assert primero.pedido.estado == "RECIBIDO_CON_PENDIENTES"


def test_hu06_ca1_6_una_linea_no_se_recibe_dos_veces(recibir, despachar, crear_item):
    """CA1.6: 409 al repetir."""
    viaje = despachar([(crear_item("1"), "1"), (crear_item("1"), "1")])
    primero = viaje.detalles.first()
    recibir(viaje, [(primero, "1")])

    with pytest.raises(TransicionNoPermitida):
        recibir(viaje, [(primero, "1")])


def test_hu06_ca1_1_solo_recibe_la_sede_de_destino(recibir, despacho, oficina):
    """CU-06.1: hacia la mina confirma la unidad minera."""
    with pytest.raises(SinPermiso):
        recibir(despacho, autor=oficina)


def test_hu06_ca1_1_rn22_con_una_version_vieja_responde_409(
    despacho, detalle, mina, publicador, reloj
):
    """RN22."""
    linea = {
        "detalle": detalle.pk,
        "cantidad_recibida": Decimal("10"),
        "estado_recepcion": "CONFORME",
    }

    with pytest.raises(ConflictoVersion):
        recepcion.confirmar_recepcion(
            despacho, [linea], mina, version=99, publicador=publicador, reloj=reloj
        )


def test_hu06_ca2_1_el_faltante_avisa_a_la_oficina(recibir, despacho, detalle, eventos):
    """CA2.1: el aviso dice cuántos ítems faltaron."""
    recibir(despacho, [(detalle, "7", "FALTANTE")])

    aviso = next(evento for evento in eventos if evento.nombre == "FaltanteRegistrado")
    assert aviso.para_avisar["faltantes"] == ["Fierro corrugado (3)"]
    assert aviso.se_audita is False


def test_hu06_ca3_1_la_reposicion_crea_un_item_nuevo_en_el_mismo_pedido(
    recibir, despacho, item, detalle, mina, publicador, reloj
):
    """CA3.1 y CA3.2: REGISTRADO, ligado al original y con la observación."""
    recibir(despacho, [(detalle, "10", "DANADO", "Llegó doblado")])

    nuevo = reposicion.solicitar_reposicion(
        despacho, item.pk, mina, publicador=publicador, reloj=reloj
    )

    item.pedido.refresh_from_db()
    assert (nuevo.pedido_id, nuevo.estado, nuevo.item_origen_id) == (
        item.pedido_id,
        "REGISTRADO",
        item.pk,
    )
    assert nuevo.tipo_origen == "REPOSICION"
    assert nuevo.observacion == "Llegó doblado"
    assert item.pedido.estado == "RECIBIDO_CON_PENDIENTES"


def test_hu06_ca3_3_sin_reposicion_el_observado_cuenta_como_final(recibir, despacho, item, detalle):
    """CA3.3: el pedido se cierra."""
    recibir(despacho, [(detalle, "10", "DIFERENTE", "Era de 3/8")])

    item.pedido.refresh_from_db()
    assert item.pedido.estado == "CERRADO"


def test_hu06_ca3_4_un_item_se_repone_una_sola_vez(
    recibir, despacho, item, detalle, mina, publicador, reloj
):
    """CA3.4."""
    recibir(despacho, [(detalle, "10", "DANADO", "Roto")])
    reposicion.solicitar_reposicion(despacho, item.pk, mina, publicador=publicador, reloj=reloj)

    with pytest.raises(ValidacionNegocio):
        reposicion.solicitar_reposicion(despacho, item.pk, mina, publicador=publicador, reloj=reloj)


def test_hu06_ca3_1_solo_se_repone_lo_observado(recibir, despacho, item, mina, publicador, reloj):
    """CA3.1: un ítem conforme no se repone."""
    recibir(despacho)

    with pytest.raises(TransicionNoPermitida):
        reposicion.solicitar_reposicion(despacho, item.pk, mina, publicador=publicador, reloj=reloj)


def test_hu07_ca4_2_la_oficina_confirma_la_llegada_del_equipo(recibir, despachar, orden, oficina):
    """CA4.2: EN_TRASLADO_A_OFICINA → EN_OFICINA."""
    viaje = despachar(equipos=[orden], sentido="HACIA_OFICINA")

    recibir(viaje, autor=oficina)

    orden.refresh_from_db()
    assert orden.estado == "EN_OFICINA"
    assert viaje.estado == "RECIBIDO"


def test_hu07_ca4_4_al_llegar_a_la_mina_el_equipo_vuelve_a_operar(
    recibir, despachar, orden_en_almacen
):
    """CA4.4: EN_OPERACION y la orden se cierra."""
    viaje = despachar(equipos=[orden_en_almacen])

    recibir(viaje)

    orden_en_almacen.refresh_from_db()
    assert orden_en_almacen.estado == "EN_OPERACION"
    assert orden_en_almacen.fecha_cierre is not None


def test_hu05_ca2_7_un_viaje_sin_carga_solo_confirma_su_llegada(recibir, despachar):
    """CA2.7: sin líneas, pasa a RECIBIDO."""
    viaje = despachar(motivo_sin_carga="Regresa vacío")

    recibir(viaje, [])

    assert viaje.estado == "RECIBIDO"
