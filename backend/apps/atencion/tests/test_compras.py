"""Responsables y compra · HU04 · CU-04.2 y CU-04.3."""

from datetime import UTC, datetime

import pytest

from apps.atencion.services import compras
from apps.pedidos.models import PedidoItem
from common.excepciones import TransicionNoPermitida, ValidacionNegocio

pytestmark = pytest.mark.django_db


@pytest.fixture
def asignar(oficina, publicador, reloj):
    def _asignar(item, responsables):
        return compras.asignar_responsables(
            item,
            responsables,
            oficina,
            version=item.version,
            publicador=publicador,
            reloj=reloj,
        )

    return _asignar


@pytest.fixture
def comprar(oficina, publicador, reloj):
    def _comprar(item, **cuerpo):
        return compras.marcar_comprado(
            item, cuerpo, oficina, version=item.version, publicador=publicador, reloj=reloj
        )

    return _comprar


def filas_de(item):
    return item.asignaciones.order_by("id")


def test_hu04_ca2_1_asigna_varios_responsables(item_por_comprar, luis, fran, asignar, eventos):
    """CA2.1. Dado un ítem POR_COMPRAR, cuando se asignan varios, entonces todos figuran como
    responsables."""
    asignar(item_por_comprar, [luis, fran])

    vigentes = filas_de(item_por_comprar).filter(fecha_retiro__isnull=True)
    assert [fila.usuario_asignado.username for fila in vigentes] == ["luis", "fran"]
    assert eventos[-1].nombre == "ResponsableAsignado"


def test_hu04_ca2_2_reasignar_guarda_quien_a_quien_y_cuando(
    item_por_comprar, oficina, fran, asignar, reloj
):
    """CA2.2. Dado un responsable que no puede, cuando otro reasigna, entonces queda quién, a
    quién y cuándo."""
    asignar(item_por_comprar, [fran])

    retirada, nueva = filas_de(item_por_comprar)
    assert (retirada.usuario_retiro, retirada.fecha_retiro) == (oficina, reloj.ahora())
    assert (nueva.usuario_asignado, nueva.usuario_asigna) == (fran, oficina)


def test_hu04_ca2_3_no_deja_un_item_sin_responsable(item_por_comprar, asignar):
    """CA2.3. Dado un único responsable, cuando se intenta quitarlo sin otro, entonces no lo
    permite."""
    with pytest.raises(ValidacionNegocio) as rechazo:
        asignar(item_por_comprar, [])

    assert rechazo.value.campo == "responsables"


def test_hu04_ca2_1_un_item_sin_decidir_no_tiene_responsables(item, luis, asignar):
    """CA2.1. Los responsables son de un ítem POR_COMPRAR o EN_ALMACEN."""
    with pytest.raises(TransicionNoPermitida):
        asignar(item, [luis])


def test_hu04_ca3_1_marcar_comprado_pasa_a_almacen_con_fecha_proveedor_y_autor(
    item_por_comprar, oficina, comprar, reloj
):
    """CA3.1. Dado un ítem POR_COMPRAR, cuando se marca como comprado, entonces pasa a
    EN_ALMACEN con fecha, proveedor opcional y quién lo marcó."""
    comprado = comprar(item_por_comprar, proveedor="  Repuestos Huallaga ")

    assert (comprado.estado, comprado.proveedor) == (PedidoItem.EN_ALMACEN, "Repuestos Huallaga")
    assert comprado.fecha_hora_compra == reloj.ahora()
    assert comprado.historial.get().usuario == oficina


def test_hu04_ca3_2_la_fecha_editada_queda_en_la_auditoria(item_por_comprar, comprar, eventos):
    """CA3.2. Dada una fecha modificada, cuando se guarda, entonces queda en la auditoría."""
    ayer = datetime(2026, 12, 17, 15, 30, tzinfo=UTC)

    comprado = comprar(item_por_comprar, fecha_hora_compra=ayer)

    assert comprado.fecha_hora_compra == ayer
    assert eventos[-1].valores_nuevos["fecha_hora_compra"] == ayer.isoformat()


def test_hu04_ca3_2_no_admite_una_fecha_de_compra_futura(item_por_comprar, comprar):
    """CA3.2. No se admite una fecha futura."""
    with pytest.raises(ValidacionNegocio) as rechazo:
        comprar(item_por_comprar, fecha_hora_compra=datetime(2026, 12, 19, tzinfo=UTC))

    assert rechazo.value.campo == "fecha_hora_compra"


def test_hu04_ca3_1_solo_se_compra_lo_que_esta_por_comprar(item, comprar):
    """CA3.1. Un ítem que no está POR_COMPRAR no se marca como comprado."""
    with pytest.raises(TransicionNoPermitida):
        comprar(item)
