import pytest

from apps.despachos.services import anulacion
from common.excepciones import ConflictoVersion, TransicionNoPermitida, ValidacionNegocio


@pytest.fixture
def anular(oficina, reloj, publicador):
    def _anular(despacho, motivo="Se registró dos veces", version=None):
        anulacion.anular_despacho(
            despacho,
            motivo,
            oficina,
            version=version or despacho.version,
            publicador=publicador,
            reloj=reloj,
        )
        despacho.refresh_from_db()
        return despacho

    return _anular


def test_hu05_ca5_1_anular_devuelve_items_y_equipos_a_como_estaban(
    despachar, anular, item, orden_en_almacen, eventos
):
    """CA5.1: ítems EN_ALMACEN, equipos al estado previo y aviso a la sede."""
    despacho = despachar([(item, "10")], [orden_en_almacen])

    anular(despacho)

    item.refresh_from_db()
    orden_en_almacen.refresh_from_db()
    assert despacho.estado == "ANULADO"
    assert item.estado == "EN_ALMACEN"
    assert item.historial.last().despacho_id == despacho.pk
    assert orden_en_almacen.estado == "EN_ALMACEN"
    assert eventos[-1].nombre == "DespachoAnulado"


def test_hu05_ca5_1_anular_exige_el_motivo(despachar, anular, item):
    """CA5.1."""
    despacho = despachar([(item, "10")])

    with pytest.raises(ValidacionNegocio):
        anular(despacho, motivo="  ")


def test_hu05_ca5_2_con_una_recepcion_no_se_anula(despachar, recibir, anular, crear_item):
    """CA5.2: 409."""
    despacho = despachar([(crear_item("1"), "1"), (crear_item("1"), "1")])
    recibir(despacho, [(despacho.detalles.first(), "1")])

    with pytest.raises(TransicionNoPermitida):
        anular(despacho)


def test_hu05_ca5_3_el_anulado_conserva_codigo_y_motivo_y_el_numero_no_se_reutiliza(
    despachar, anular, item
):
    """CA5.3."""
    despacho = despachar([(item, "10")])
    anular(despacho)
    item.refresh_from_db()

    otro = despachar([(item, "10")])

    assert despacho.codigo == "DES-2026-00001"
    assert despacho.motivo_anulacion == "Se registró dos veces"
    assert otro.codigo == "DES-2026-00002"


def test_hu05_ca5_4_los_pedidos_vuelven_a_estar_en_atencion(despachar, anular, item):
    """CA5.4."""
    despacho = despachar([(item, "10")])

    anular(despacho)

    item.pedido.refresh_from_db()
    assert item.pedido.estado == "EN_ATENCION"


def test_hu05_ca5_1_rn22_con_una_version_vieja_responde_409(despachar, anular, item):
    """RN22."""
    despacho = despachar([(item, "10")])

    with pytest.raises(ConflictoVersion):
        anular(despacho, version=99)
