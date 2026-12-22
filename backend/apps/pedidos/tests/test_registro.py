"""Registrar un pedido · HU02 · CU-02.1, CU-02.3, CU-02.4 y CU-01.5."""

from datetime import UTC, date, datetime
from decimal import Decimal
from io import BytesIO

import pytest
from django.core.files.uploadedfile import SimpleUploadedFile
from PIL import Image

from apps.catalogos.models import ItemCatalogo
from apps.cuentas.tests.factories import UsuarioFactory
from apps.pedidos.models import Pedido, PedidoItem, PedidoLectura
from apps.pedidos.repositories import PedidoRepositorio
from apps.pedidos.services import registro
from common.excepciones import ValidacionNegocio

from .factories import SolicitanteFactory

pytestmark = pytest.mark.django_db


def registrar(pedido_nuevo, autor, publicador, reloj):
    return registro.registrar_pedido(pedido_nuevo, autor, publicador=publicador, reloj=reloj)


def crear_imagen(lado=20, formato="JPEG") -> SimpleUploadedFile:
    contenido = BytesIO()
    Image.new("RGB", (lado, lado), "gray").save(contenido, formato)
    return SimpleUploadedFile("foto.jpg", contenido.getvalue(), content_type="image/jpeg")


def test_hu02_ca1_1_crea_el_pedido_enviado_con_su_codigo_e_items(
    mina, pedido_nuevo, publicador, eventos, reloj
):
    """CA1.1. Dada la cabecera y un ítem completos, cuando se envía, entonces se crea con código
    PED-AAAA-NNNNN en estado ENVIADO."""
    pedido, creado = registrar(pedido_nuevo(), mina, publicador, reloj)

    assert creado is True
    assert (pedido.codigo, pedido.estado, pedido.canal) == ("PED-2026-00001", "ENVIADO", "SISTEMA")
    assert pedido.usuario_solicitante == pedido.usuario_registro == mina
    assert [(item.descripcion, item.estado) for item in pedido.items.all()] == [
        ("Manguera 1/2", "REGISTRADO")
    ]
    assert [
        (evento.nombre, evento.codigo_entidad) for evento in eventos if evento.entidad == "pedido"
    ] == [("PedidoRegistrado", "PED-2026-00001")]
    assert pedido.historial.get().estado_nuevo == "ENVIADO"
    assert pedido.items.get().historial.get().evento == "registrar"


def test_hu02_ca1_1_el_correlativo_avanza_y_reinicia_cada_ano(
    mina, pedido_nuevo, publicador, reloj
):
    """CA1.1. Dados dos pedidos del mismo año y uno del siguiente, cuando se registran, entonces
    el número avanza y vuelve a empezar (RN18)."""
    primero, _ = registrar(pedido_nuevo(), mina, publicador, reloj)
    segundo, _ = registrar(pedido_nuevo(), mina, publicador, reloj)
    reloj.instante = datetime(2027, 1, 2, 12, 0, tzinfo=UTC)
    fecha = date(2027, 1, 3)
    llenado = datetime(2027, 1, 2, 12, 0, tzinfo=UTC)
    tercero, _ = registrar(
        pedido_nuevo(fecha_necesaria=fecha, fecha_hora_dispositivo=llenado), mina, publicador, reloj
    )

    assert [primero.codigo, segundo.codigo, tercero.codigo] == [
        "PED-2026-00001",
        "PED-2026-00002",
        "PED-2027-00001",
    ]


@pytest.mark.parametrize(
    ("cambio_en_el_item", "campo"),
    [
        ({"descripcion": "  "}, "items.0.descripcion"),
        ({"unidad_medida": None}, "items.0.unidad_medida"),
        ({"cantidad": Decimal("0")}, "items.0.cantidad"),
        ({"cantidad": Decimal("-1")}, "items.0.cantidad"),
        ({"cantidad": None}, "items.0.cantidad"),
    ],
)
def test_hu02_ca1_2_un_item_incompleto_no_envia_el_pedido(
    mina, pedido_nuevo, publicador, reloj, cambio_en_el_item, campo
):
    """CA1.2. Dado un ítem sin descripción, sin unidad o con cantidad no positiva, cuando se envía,
    entonces se señala el dato y no se guarda nada."""
    datos_del_pedido = pedido_nuevo()
    datos_del_pedido["items"][0].update(cambio_en_el_item)

    with pytest.raises(ValidacionNegocio) as rechazo:
        registrar(datos_del_pedido, mina, publicador, reloj)

    assert rechazo.value.campo == campo
    assert Pedido.objects.count() == 0


def test_hu02_ca1_2_un_pedido_sin_items_no_se_envia(mina, pedido_nuevo, publicador, reloj):
    """CA1.2. Dado un pedido sin ningún ítem, cuando se envía, entonces se rechaza."""
    with pytest.raises(ValidacionNegocio):
        registrar(pedido_nuevo(items=[]), mina, publicador, reloj)


def test_hu02_ca1_3_un_urgente_exige_el_motivo(mina, pedido_nuevo, publicador, reloj):
    """CA1.3. Dado un pedido urgente sin motivo, cuando se envía, entonces exige el motivo."""
    with pytest.raises(ValidacionNegocio) as rechazo:
        registrar(pedido_nuevo(tipo="URGENTE", motivo_urgencia=" "), mina, publicador, reloj)

    assert rechazo.value.campo == "motivo_urgencia"


def test_hu02_ca1_4_la_fecha_no_puede_ser_anterior_al_dia_del_pedido(
    mina, pedido_nuevo, publicador, reloj
):
    """CA1.4. Dada una fecha necesaria anterior al día en que se llenó el pedido, cuando se envía,
    entonces se rechaza."""
    with pytest.raises(ValidacionNegocio) as rechazo:
        registrar(pedido_nuevo(fecha_necesaria=date(2026, 12, 17)), mina, publicador, reloj)

    assert rechazo.value.campo == "fecha_necesaria"


def test_hu02_ca1_4_un_borrador_enviado_tarde_conserva_su_fecha(
    mina, pedido_nuevo, publicador, reloj
):
    """CA1.4. Dado un borrador llenado el 16/12 para el 17/12 y enviado el 18/12, cuando se envía,
    entonces se acepta: la fecha se compara con el día en que se llenó (RF08)."""
    pedido, _ = registrar(
        pedido_nuevo(
            fecha_necesaria=date(2026, 12, 17),
            fecha_hora_dispositivo=datetime(2026, 12, 16, 15, 0, tzinfo=UTC),
        ),
        mina,
        publicador,
        reloj,
    )

    assert pedido.fecha_necesaria == date(2026, 12, 17)


def test_hu02_ca1_5_guarda_la_foto_de_un_item(
    mina, pedido_nuevo, publicador, reloj, settings, tmp_path
):
    """CA1.5. Dada una foto ya comprimida, cuando se envía el pedido, entonces queda guardada."""
    settings.MEDIA_ROOT = tmp_path
    datos_del_pedido = pedido_nuevo()
    datos_del_pedido["items"][0]["foto"] = crear_imagen()

    pedido, _ = registrar(datos_del_pedido, mina, publicador, reloj)

    assert pedido.items.get().foto.name.startswith("fotos/items/")


@pytest.mark.parametrize(
    ("archivo", "mensaje"),
    [
        (SimpleUploadedFile("foto.jpg", b"esto no es una imagen"), "imagen"),
        (SimpleUploadedFile("foto.jpg", b"x" * (1024 * 1024 + 1)), "1 MB"),
    ],
)
def test_hu02_ca1_5_rechaza_una_foto_pesada_o_que_no_es_imagen(
    mina, pedido_nuevo, publicador, reloj, archivo, mensaje
):
    """CA1.5. Dada una foto de más de 1 MB o que no es imagen, cuando se envía, entonces se
    rechaza (ADR-16)."""
    datos_del_pedido = pedido_nuevo()
    datos_del_pedido["items"][0]["foto"] = archivo

    with pytest.raises(ValidacionNegocio) as rechazo:
        registrar(datos_del_pedido, mina, publicador, reloj)

    assert mensaje in rechazo.value.mensaje
    assert rechazo.value.campo == "items.0.foto"


def test_hu02_ca3_3_el_mismo_envio_repetido_no_duplica_el_pedido(
    mina, pedido_nuevo, publicador, eventos, reloj
):
    """CA3.3. Dado un envío interrumpido, cuando se reintenta con el mismo identificador, entonces
    el pedido queda una sola vez y se devuelve el mismo."""
    datos_del_pedido = pedido_nuevo()

    primero, creado_primero = registrar(datos_del_pedido, mina, publicador, reloj)
    segundo, creado_segundo = registrar(datos_del_pedido, mina, publicador, reloj)

    assert (creado_primero, creado_segundo) == (True, False)
    assert segundo.pk == primero.pk
    assert Pedido.objects.count() == 1
    assert len([evento for evento in eventos if evento.entidad == "pedido"]) == 1


def test_hu02_ca3_3_el_identificador_de_otro_usuario_no_revela_su_pedido(
    mina, pedido_nuevo, publicador, reloj
):
    """CA3.3. Dado el identificador de un pedido de otra persona, cuando se reenvía, entonces se
    rechaza sin entregarlo."""
    datos_del_pedido = pedido_nuevo()
    registrar(datos_del_pedido, mina, publicador, reloj)

    with pytest.raises(ValidacionNegocio):
        registrar(datos_del_pedido, SolicitanteFactory(), publicador, reloj)


def test_hu02_ca4_1_la_oficina_registra_a_nombre_del_solicitante(
    oficina, pedido_nuevo, publicador, eventos, reloj
):
    """CA4.1. Dado un usuario de oficina, cuando elige solicitante y canal, entonces el pedido
    queda a nombre del solicitante y la auditoría guarda quién lo ingresó."""
    solicitante = SolicitanteFactory()

    pedido, _ = registrar(
        pedido_nuevo(usuario_solicitante=solicitante, canal="LLAMADA"), oficina, publicador, reloj
    )

    assert (pedido.usuario_solicitante, pedido.usuario_registro, pedido.canal) == (
        solicitante,
        oficina,
        "LLAMADA",
    )
    assert [evento.usuario_id for evento in eventos if evento.entidad == "pedido"] == [oficina.pk]


def test_hu02_ca4_1_el_solicitante_puede_ser_cualquier_usuario_activo(
    oficina, pedido_nuevo, publicador, reloj
):
    """CA4.1. Dado un solicitante de la propia oficina, cuando se registra, entonces se acepta
    (decisión del 21/12/2026)."""
    otra_persona = UsuarioFactory(username="oficina.otra")

    pedido, _ = registrar(
        pedido_nuevo(usuario_solicitante=otra_persona, canal="MENSAJERIA"),
        oficina,
        publicador,
        reloj,
    )

    assert pedido.usuario_solicitante == otra_persona


def test_hu02_ca4_2_el_pedido_de_la_oficina_nace_leido(oficina, pedido_nuevo, publicador, reloj):
    """CA4.2. Dado un pedido registrado por la oficina, cuando se guarda, entonces queda leído por
    quien lo registró (RN20)."""
    pedido, _ = registrar(
        pedido_nuevo(usuario_solicitante=SolicitanteFactory(), canal="LLAMADA"),
        oficina,
        publicador,
        reloj,
    )

    assert PedidoLectura.objects.get().usuario == oficina
    assert pedido.estado == "LEIDO"
    assert [fila.estado_nuevo for fila in pedido.historial.all()] == ["ENVIADO", "LEIDO"]


@pytest.mark.parametrize(
    ("cambios", "campo"),
    [
        ({"canal": "LLAMADA"}, "usuario_solicitante"),
        ({"usuario_solicitante": "otro"}, "canal"),
        ({"usuario_solicitante": "otro", "canal": "SISTEMA"}, "canal"),
        ({"usuario_solicitante": "autor", "canal": "LLAMADA"}, "usuario_solicitante"),
    ],
)
def test_hu02_ca4_4_la_oficina_debe_indicar_solicitante_y_canal(
    oficina, pedido_nuevo, publicador, reloj, cambios, campo
):
    """CA4.4. Dado un pedido de la oficina sin solicitante o sin canal, cuando se guarda, entonces
    exige ambos; y el solicitante no puede ser quien registra."""
    solicitantes = {"otro": SolicitanteFactory(), "autor": oficina}
    if "usuario_solicitante" in cambios:
        cambios = {**cambios, "usuario_solicitante": solicitantes[cambios["usuario_solicitante"]]}

    with pytest.raises(ValidacionNegocio) as rechazo:
        registrar(pedido_nuevo(**cambios), oficina, publicador, reloj)

    assert rechazo.value.campo == campo


def test_hu01_ca5_1_la_descripcion_nueva_entra_al_catalogo(mina, pedido_nuevo, publicador, reloj):
    """CU-01.5 CA5.1. Dada una descripción que no está en el catálogo, cuando se registra el
    pedido, entonces se incorpora y el ítem queda enlazado."""
    pedido, _ = registrar(pedido_nuevo(), mina, publicador, reloj)

    item_de_catalogo = ItemCatalogo.objects.get(nombre="Manguera 1/2")
    assert PedidoItem.objects.get(pedido=pedido).item_catalogo == item_de_catalogo


def test_hu01_ca5_2_la_misma_descripcion_escrita_distinto_no_se_duplica(
    mina, pedido_nuevo, publicador, reloj
):
    """CU-01.5 CA5.2. Dada la misma descripción con otras mayúsculas, cuando se registra, entonces
    no se duplica en el catálogo."""
    registrar(pedido_nuevo(), mina, publicador, reloj)
    repetido = pedido_nuevo()
    repetido["items"][0]["descripcion"] = "MANGUERA  1/2"

    registrar(repetido, mina, publicador, reloj)

    assert ItemCatalogo.objects.count() == 1


def test_hu02_ca3_3_dos_envios_a_la_vez_dejan_un_solo_pedido(
    mina, pedido_nuevo, publicador, reloj, monkeypatch
):
    """CA3.3. Dado que dos envíos del mismo borrador se cruzan, cuando el segundo intenta
    guardarlo, entonces recibe el que ya se creó."""
    datos_del_pedido = pedido_nuevo()
    primero, _ = registrar(datos_del_pedido, mina, publicador, reloj)
    buscar_de_verdad = PedidoRepositorio.obtener_por_uuid
    respuestas = [None]  # la primera búsqueda todavía no ve el pedido del otro envío

    def buscar_con_retraso(uuid_cliente):
        return respuestas.pop() if respuestas else buscar_de_verdad(uuid_cliente)

    monkeypatch.setattr(PedidoRepositorio, "obtener_por_uuid", buscar_con_retraso)

    segundo, creado = registrar(datos_del_pedido, mina, publicador, reloj)

    assert (segundo.pk, creado) == (primero.pk, False)
    assert Pedido.objects.count() == 1
