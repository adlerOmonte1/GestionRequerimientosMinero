"""API de la atención · HU03 y HU04 (rutas de docs/arquitectura/api/README.md)."""

import pytest

from apps.pedidos.models import Pedido, PedidoItem
from apps.pedidos.tests.factories import PedidoFactory, PedidoItemFactory

pytestmark = pytest.mark.django_db

API = "/api/v1/"
BANDEJA = f"{API}pedidos/bandeja/"
ITEMS = f"{API}items/"


@pytest.fixture
def cliente(api_como, oficina):
    return api_como(oficina)


def ruta(item, accion) -> str:
    return f"{ITEMS}{item.pk}/{accion}/"


def test_hu03_ca1_1_la_bandeja_entrega_los_grupos(cliente):
    """CA1.1. Dados pedidos sin leer e ítems sin decisión, entonces llegan agrupados."""
    item = PedidoItemFactory()

    respuesta = cliente.get(BANDEJA)

    assert respuesta.status_code == 200
    assert [fila["codigo"] for fila in respuesta.data["sin_leer"]] == [item.pedido.codigo]
    assert [fila["id"] for fila in respuesta.data["sin_decision"]] == [item.pk]
    assert respuesta.data["en_consulta"] == []


@pytest.mark.parametrize("perfil", ["mina", "administrador"])
def test_hu03_ca2_4_la_atencion_es_solo_de_la_oficina(api_como, request, perfil):
    """CA2.4 y RNF11. La unidad minera y el Administrador no leen ni deciden como oficina."""
    cliente = api_como(request.getfixturevalue(perfil))
    item = PedidoItemFactory()

    assert cliente.get(BANDEJA).status_code == 403
    assert cliente.get(ITEMS).status_code == 403
    assert cliente.post(f"{API}pedidos/{item.pedido.codigo}/leido/").status_code == 403
    assert cliente.post(ruta(item, "decidir"), {"opcion": "STOCK", "version": 1}).status_code == 403


def test_hu03_ca2_1_marcar_leido_devuelve_el_detalle_con_las_lecturas(cliente, oficina):
    """CA2.1 y CA2.2. Al abrir un pedido ENVIADO queda LEIDO y se ve quién lo leyó."""
    pedido = PedidoItemFactory().pedido

    respuesta = cliente.post(f"{API}pedidos/{pedido.codigo}/leido/")

    assert respuesta.status_code == 200
    assert respuesta.data["estado"] == Pedido.LEIDO
    assert [lectura["usuario_id"] for lectura in respuesta.data["lecturas"]] == [oficina.pk]


def test_hu04_ca1_1_decidir_comprar_por_la_api(cliente, oficina):
    """CA1.1. La respuesta trae el ítem con su estado y sus responsables."""
    item = PedidoItemFactory()
    cuerpo = {"opcion": "COMPRAR", "responsables": [oficina.pk], "version": 1}

    respuesta = cliente.post(ruta(item, "decidir"), cuerpo, format="json")

    assert respuesta.status_code == 200, respuesta.data
    assert respuesta.data["estado"] == PedidoItem.POR_COMPRAR
    assert [persona["id"] for persona in respuesta.data["responsables"]] == [oficina.pk]


def test_hu04_ca4_1_el_detalle_muestra_el_vinculo_de_las_dos_lineas(cliente, oficina):
    """CA4.2. Dadas las dos líneas, cuando se consultan, entonces muestran su vínculo."""
    item = PedidoItemFactory()
    parte = {"cantidad": "1", "opcion": "STOCK", "responsables": [oficina.pk]}
    cuerpo = {"opcion": "PARCIAL", "partes": [parte, parte], "version": 1}

    cliente.post(ruta(item, "decidir"), cuerpo, format="json")
    detalle = cliente.get(f"{API}pedidos/{item.pedido.codigo}/").data

    primera, saldo = detalle["items"]
    assert primera["numeros_derivados"] == [2]
    assert (saldo["numero_origen"], saldo["cantidad"]) == (1, "1.000")


def test_hu04_ca1_5_responde_400_con_el_campo_que_falta(cliente):
    """CA1.5. Sin el dato obligatorio responde 400 e indica el campo."""
    item = PedidoItemFactory()

    respuesta = cliente.post(ruta(item, "decidir"), {"opcion": "CONSULTAR", "version": 1})

    assert respuesta.status_code == 400
    assert "pregunta" in str(respuesta.data)


def test_hu04_ca1_8_responde_409_si_la_version_es_vieja(cliente, oficina):
    """CA1.8. Sobre una versión anterior responde 409."""
    item = PedidoItemFactory(version=2)
    cuerpo = {"opcion": "STOCK", "responsables": [oficina.pk], "version": 1}

    assert cliente.post(ruta(item, "decidir"), cuerpo, format="json").status_code == 409


def test_hu04_ca3_3_el_proveedor_escrito_queda_como_sugerencia(cliente):
    """CA3.3. Dado un proveedor escrito por primera vez, entonces queda como sugerencia."""
    item = PedidoItemFactory(estado=PedidoItem.POR_COMPRAR)
    cuerpo = {"proveedor": "Repuestos Huallaga", "version": 1}

    comprado = cliente.post(ruta(item, "marcar-comprado"), cuerpo, format="json")

    assert comprado.status_code == 200, comprado.data
    assert cliente.get(f"{ITEMS}proveedores/").data == ["Repuestos Huallaga"]


def test_hu04_ca5_2_los_no_enviados_se_listan_con_motivo_solicitante_y_fecha(cliente):
    """CA5.2. Dados ítems NO_ENVIADO, entonces se listan con su motivo, pedido, solicitante y
    fecha."""
    item = PedidoItemFactory()
    motivo = item.__class__._meta.get_field("motivo_no_envio").related_model.objects.first()
    cuerpo = {"opcion": "NO_ENVIAR", "motivo_no_envio": motivo.pk, "version": 1}
    cliente.post(ruta(item, "decidir"), cuerpo, format="json")

    respuesta = cliente.get(ITEMS, {"estado": "NO_ENVIADO"})

    (fila,) = respuesta.data["results"]
    assert fila["motivo_no_envio_nombre"] == motivo.nombre
    assert fila["pedido_codigo"] == item.pedido.codigo
    assert fila["solicitante"] and fila["fecha_decision"] and fila["decidido_por"]


def test_hu04_ca2_1_mis_encargos_son_los_que_me_toca_comprar_o_separar(cliente, oficina, api_como):
    """CA2.1. Un ítem asignado aparece en «Mis encargos» hasta que se compra."""
    pedido = PedidoFactory()
    para_comprar = PedidoItemFactory(pedido=pedido)
    cuerpo = {"opcion": "COMPRAR", "responsables": [oficina.pk], "version": 1}
    cliente.post(ruta(para_comprar, "decidir"), cuerpo, format="json")

    antes = cliente.get(ITEMS, {"mis_encargos": "true"}).data["count"]
    cliente.post(ruta(para_comprar, "marcar-comprado"), {"version": 2}, format="json")
    despues = cliente.get(ITEMS, {"mis_encargos": "true"}).data["count"]

    assert (antes, despues) == (1, 0)


def test_hu04_ca8_5_el_estado_del_pedido_no_se_cambia_a_mano(cliente):
    """CA8.5. No hay forma de escribir el estado del pedido: solo se anula (RN02)."""
    pedido = PedidoFactory()

    respuesta = cliente.patch(f"{API}pedidos/{pedido.codigo}/", {"estado": "CERRADO"})

    assert respuesta.status_code == 405
