"""Corregir, agregar, anular y responder · HU02 · CU-02.5, CU-02.6 y CU-02.7."""

from decimal import Decimal

import pytest

from apps.pedidos.models import ConsultaItem, Pedido, PedidoItem, PedidoLectura
from apps.pedidos.services import anulacion, consultas, edicion
from common.excepciones import ConflictoVersion, TransicionNoPermitida, ValidacionNegocio

from .factories import ConsultaItemFactory, PedidoFactory, PedidoItemFactory

pytestmark = pytest.mark.django_db


@pytest.fixture
def item(db):
    return PedidoItemFactory(descripcion="Llave Stilson", cantidad=Decimal("1"))


def editar(item, cambios, publicador, reloj, version=None):
    return edicion.editar_item(
        item,
        cambios,
        item.pedido.usuario_solicitante,
        version=version or item.version,
        publicador=publicador,
        reloj=reloj,
    )


def anular(item, publicador, reloj, motivo="Ya no se necesita", version=None):
    return anulacion.anular_item(
        item,
        motivo,
        item.pedido.usuario_solicitante,
        version=version or item.version,
        publicador=publicador,
        reloj=reloj,
    )


def test_hu02_ca5_1_edita_un_item_sin_leer_y_guarda_el_valor_anterior(
    item, publicador, eventos, reloj
):
    """CA5.1. Dado un ítem REGISTRADO de un pedido sin leer, cuando se edita, entonces se guarda y
    el historial conserva el valor anterior."""
    editado = editar(item, {"cantidad": Decimal("4")}, publicador, reloj)

    assert (editado.cantidad, editado.version) == (Decimal("4"), 2)
    assert editado.historial.get().comentario == "Antes: cantidad 1"
    (evento,) = eventos
    assert (evento.nombre, evento.accion) == ("ItemEditado", "MODIFICAR")
    assert evento.valores_anteriores["cantidad"] == "1.000"
    assert evento.valores_nuevos["cantidad"] == "4.000"


def test_hu02_ca5_2_no_edita_un_item_de_un_pedido_ya_leido(item, publicador, reloj, oficina):
    """CA5.2. Dado un pedido leído por la oficina, cuando se intenta editar un ítem, entonces no
    lo permite y ofrece agregar uno nuevo o anularlo."""
    PedidoLectura.objects.create(pedido=item.pedido, usuario=oficina)

    with pytest.raises(TransicionNoPermitida) as rechazo:
        editar(item, {"cantidad": Decimal("4")}, publicador, reloj)

    assert "agregue" in rechazo.value.mensaje


def test_hu02_ca5_1_no_edita_un_item_que_ya_no_esta_registrado(item, publicador, reloj):
    """CA5.1. Dado un ítem que ya no está REGISTRADO, cuando se edita, entonces se rechaza."""
    item.estado = PedidoItem.EN_ALMACEN
    item.save(update_fields=["estado"])

    with pytest.raises(TransicionNoPermitida):
        editar(item, {"cantidad": Decimal("4")}, publicador, reloj)


def test_hu02_ca5_1_con_una_version_vieja_hay_conflicto(item, publicador, reloj):
    """CA5.1. Dado un cambio sobre una versión anterior del ítem, cuando se guarda, entonces hay
    conflicto y no se pisa lo nuevo (RN22)."""
    editar(item, {"cantidad": Decimal("2")}, publicador, reloj)

    with pytest.raises(ConflictoVersion):
        editar(item, {"cantidad": Decimal("9")}, publicador, reloj, version=1)


def test_hu02_ca5_3_agrega_un_item_a_un_pedido_abierto(publicador, eventos, reloj, unidad):
    """CA5.3. Dado un pedido no cerrado ni anulado, cuando se agrega un ítem, entonces queda
    REGISTRADO y el estado del pedido se recalcula."""
    pedido = PedidoFactory()
    PedidoItemFactory(pedido=pedido, estado=PedidoItem.EN_ALMACEN)
    pedido.estado = Pedido.EN_ATENCION
    pedido.save(update_fields=["estado"])

    (nuevo,) = edicion.agregar_items(
        pedido,
        [{"descripcion": "Teflón", "cantidad": Decimal("4"), "unidad_medida": unidad}],
        pedido.usuario_solicitante,
        publicador=publicador,
        reloj=reloj,
    )

    assert (nuevo.estado, nuevo.pedido_id) == ("REGISTRADO", pedido.pk)
    assert nuevo.historial.get().evento == "agregar"
    assert [evento.nombre for evento in eventos if evento.entidad == "pedido_item"] == [
        "ItemAgregado"
    ]


@pytest.mark.parametrize("estado", ["CERRADO", "ANULADO"])
def test_hu02_ca5_4_no_agrega_items_a_un_pedido_cerrado_o_anulado(
    estado, publicador, reloj, unidad
):
    """CA5.4. Dado un pedido CERRADO o ANULADO, cuando se agrega un ítem, entonces no lo permite y
    propone un pedido nuevo."""
    pedido = PedidoFactory(estado=estado)

    with pytest.raises(TransicionNoPermitida) as rechazo:
        edicion.agregar_items(
            pedido,
            [{"descripcion": "Teflón", "cantidad": Decimal("1"), "unidad_medida": unidad}],
            pedido.usuario_solicitante,
            publicador=publicador,
            reloj=reloj,
        )

    assert "pedido nuevo" in rechazo.value.mensaje


@pytest.mark.parametrize(
    "estado",
    ["REGISTRADO", "EN_CONSULTA", "POR_COMPRAR", "EN_ALMACEN", "POSTERGADO", "FALTANTE"],
)
def test_hu02_ca6_1_anula_un_item_con_motivo(estado, publicador, eventos, reloj):
    """CA6.1. Dado un ítem que aún no se despachó, cuando se anula con motivo, entonces pasa a
    ANULADO y el pedido se recalcula."""
    extra = {"motivo_postergacion": "x", "fecha_prevista": reloj.ahora().date()}
    item = PedidoItemFactory(estado=estado, **(extra if estado == "POSTERGADO" else {}))

    anulado = anular(item, publicador, reloj)

    assert (anulado.estado, anulado.motivo_anulacion) == ("ANULADO", "Ya no se necesita")
    assert anulado.pedido.estado == "ANULADO"  # era su único ítem
    assert "ItemAnulado" in [evento.nombre for evento in eventos]


def test_hu02_ca6_1_anular_exige_el_motivo(item, publicador, reloj):
    """CA6.1. Dado un ítem, cuando se anula sin motivo, entonces se rechaza."""
    with pytest.raises(ValidacionNegocio) as rechazo:
        anular(item, publicador, reloj, motivo="  ")

    assert rechazo.value.campo == "motivo"


def test_hu02_ca6_2_no_anula_un_item_despachado(publicador, reloj):
    """CA6.2. Dado un ítem DESPACHADO, cuando se intenta anular, entonces no lo permite y remite a
    la recepción."""
    item = PedidoItemFactory(estado=PedidoItem.DESPACHADO)

    with pytest.raises(TransicionNoPermitida) as rechazo:
        anular(item, publicador, reloj)

    assert "recepción" in rechazo.value.mensaje


def test_hu02_ca6_3_anula_el_pedido_completo(publicador, eventos, reloj):
    """CA6.3. Dado un pedido sin ítems despachados, cuando se anula con motivo, entonces todos sus
    ítems y el pedido pasan a ANULADO."""
    pedido = PedidoFactory()
    PedidoItemFactory(pedido=pedido)
    PedidoItemFactory(pedido=pedido, estado=PedidoItem.EN_ALMACEN)

    anulado = anulacion.anular_pedido(
        pedido,
        "Se canceló el trabajo",
        pedido.usuario_solicitante,
        version=1,
        publicador=publicador,
        reloj=reloj,
    )

    assert anulado.estado == "ANULADO"
    assert set(anulado.items.values_list("estado", flat=True)) == {"ANULADO"}
    assert "PedidoAnulado" in [evento.nombre for evento in eventos]


def test_hu02_ca6_4_no_anula_un_pedido_con_algo_despachado(publicador, reloj):
    """CA6.4. Dado un pedido con un ítem despachado, cuando se anula completo, entonces no lo
    permite."""
    pedido = PedidoFactory()
    PedidoItemFactory(pedido=pedido)
    PedidoItemFactory(pedido=pedido, estado=PedidoItem.DESPACHADO)

    with pytest.raises(TransicionNoPermitida):
        anulacion.anular_pedido(
            pedido, "x", pedido.usuario_solicitante, version=1, publicador=publicador, reloj=reloj
        )

    assert set(pedido.items.values_list("estado", flat=True)) == {"REGISTRADO", "DESPACHADO"}


def test_hu02_ca6_6_lo_anulado_se_conserva_con_motivo_autor_y_fecha(item, publicador, reloj):
    """CA6.6. Dado un ítem anulado, cuando se consulta, entonces sigue visible con su motivo, autor
    y fecha."""
    anular(item, publicador, reloj)

    guardado = PedidoItem.objects.get(pk=item.pk)
    assert (guardado.motivo_anulacion, guardado.usuario_anulacion, guardado.fecha_anulacion) == (
        "Ya no se necesita",
        item.pedido.usuario_solicitante,
        reloj.ahora(),
    )


def test_hu02_ca7_1_la_respuesta_devuelve_el_item_a_registrado(publicador, eventos, reloj, mina):
    """CA7.1. Dado un ítem EN_CONSULTA, cuando la unidad minera responde, entonces la respuesta
    queda en el pedido y el ítem vuelve a REGISTRADO."""
    consulta = ConsultaItemFactory()
    item = consulta.pedido_item

    respondido = consultas.responder_consulta(
        item, " Sí, sirve ", mina, version=item.version, publicador=publicador, reloj=reloj
    )

    consulta.refresh_from_db()
    assert respondido.estado == "REGISTRADO"
    assert (consulta.respuesta, consulta.usuario_respuesta, consulta.fecha_respuesta) == (
        "Sí, sirve",
        mina,
        reloj.ahora(),
    )
    assert [evento.nombre for evento in eventos] == ["ConsultaRespondida"]


@pytest.mark.parametrize("respuesta", ["", "   "])
def test_hu02_ca7_2_una_respuesta_vacia_se_rechaza(respuesta, publicador, reloj, mina):
    """CA7.2. Dada una respuesta vacía, cuando se envía, entonces se rechaza."""
    consulta = ConsultaItemFactory()

    with pytest.raises(ValidacionNegocio):
        consultas.responder_consulta(
            consulta.pedido_item,
            respuesta,
            mina,
            version=1,
            publicador=publicador,
            reloj=reloj,
        )

    assert ConsultaItem.objects.get().respuesta is None


def test_hu02_ca7_3_el_historial_guarda_pregunta_y_respuesta(publicador, reloj, mina):
    """CA7.3. Dada una consulta respondida, cuando se revisa el historial, entonces muestra la
    pregunta y la respuesta con sus autores."""
    consulta = ConsultaItemFactory()

    consultas.responder_consulta(
        consulta.pedido_item, "Sirve", mina, version=1, publicador=publicador, reloj=reloj
    )

    fila = consulta.pedido_item.historial.get()
    assert (fila.evento, fila.estado_anterior, fila.estado_nuevo, fila.usuario) == (
        "responder",
        "EN_CONSULTA",
        "REGISTRADO",
        mina,
    )
    assert fila.comentario == "Sirve"
    assert ConsultaItem.objects.get().pregunta == "¿Sirve de 14 pulgadas?"


def test_hu02_ca7_1_responder_un_item_sin_consulta_da_409(item, publicador, reloj, mina):
    """CA7.1. Dado un ítem que ya no está EN_CONSULTA, cuando se responde, entonces se rechaza."""
    with pytest.raises(TransicionNoPermitida):
        consultas.responder_consulta(
            item, "Sirve", mina, version=1, publicador=publicador, reloj=reloj
        )
