"""API de pedidos e ítems · HU02 · CU-02.1 a CU-02.8 (rutas del D08 §6)."""

import json
import uuid
from datetime import timedelta
from io import BytesIO

import pytest
from django.core.files.uploadedfile import SimpleUploadedFile
from django.utils import timezone
from PIL import Image

from apps.catalogos.models import UnidadMedida
from apps.pedidos.models import PedidoItem

from .factories import (
    ConsultaItemFactory,
    PedidoFactory,
    PedidoItemFactory,
    SolicitanteFactory,
)

pytestmark = pytest.mark.django_db

PEDIDOS = "/api/v1/pedidos/"


def cuerpo_de_pedido(**cambios) -> dict:
    hoy = timezone.localdate()
    cuerpo = {
        "uuid_cliente": str(uuid.uuid4()),
        "tipo": "REGULAR",
        "fecha_necesaria": (hoy + timedelta(days=1)).isoformat(),
        "fecha_hora_dispositivo": timezone.now().isoformat(),
        "items": [
            {
                "descripcion": "Manguera hidráulica 1/2",
                "cantidad": "3",
                "unidad_medida": UnidadMedida.objects.order_by("id").first().pk,
            }
        ],
    }
    cuerpo.update(cambios)
    return cuerpo


def registrar(cliente, **cambios):
    respuesta = cliente.post(PEDIDOS, cuerpo_de_pedido(**cambios), format="json")
    assert respuesta.status_code == 201, respuesta.data
    return respuesta.data


def crear_foto() -> SimpleUploadedFile:
    contenido = BytesIO()
    Image.new("RGB", (30, 30), "orange").save(contenido, "JPEG")
    return SimpleUploadedFile("foto.jpg", contenido.getvalue(), content_type="image/jpeg")


def test_hu02_ca1_1_registrar_responde_201_con_el_codigo(api_como, mina):
    """CA1.1. Dado un usuario de mina, cuando envía el pedido, entonces responde 201 con su código
    y estado ENVIADO."""
    pedido = registrar(api_como(mina))

    assert pedido["codigo"].startswith("PED-")
    assert pedido["estado"] == "ENVIADO"
    assert pedido["items"][0]["descripcion"] == "Manguera hidráulica 1/2"


def test_hu02_ca3_3_el_reenvio_responde_200_con_el_mismo_pedido(api_como, mina):
    """CA3.3. Dado el mismo identificador, cuando se reenvía, entonces responde 200 con el mismo
    pedido."""
    cliente = api_como(mina)
    cuerpo = cuerpo_de_pedido()

    primero = cliente.post(PEDIDOS, cuerpo, format="json")
    segundo = cliente.post(PEDIDOS, cuerpo, format="json")

    assert (primero.status_code, segundo.status_code) == (201, 200)
    assert segundo.data["codigo"] == primero.data["codigo"]


def test_hu02_ca1_2_un_item_sin_unidad_responde_400_con_su_campo(api_como, mina):
    """CA1.2. Dado un ítem sin unidad, cuando se envía, entonces responde 400 y señala el dato."""
    cuerpo = cuerpo_de_pedido()
    del cuerpo["items"][0]["unidad_medida"]

    respuesta = api_como(mina).post(PEDIDOS, cuerpo, format="json")

    assert respuesta.status_code == 400
    assert respuesta.data["campo"] == "items.0.unidad_medida"


def test_hu02_ca1_5_la_foto_viaja_en_multipart_y_solo_se_descarga_con_sesion(
    api, api_como, mina, settings, tmp_path
):
    """CA1.5. Dado un pedido con foto, cuando se envía y se abre, entonces la foto se entrega solo
    a quien inició sesión (ADR-16)."""
    settings.MEDIA_ROOT = tmp_path
    cuerpo = {"pedido": json.dumps(cuerpo_de_pedido()), "foto_0": crear_foto()}

    creado = api_como(mina).post(PEDIDOS, cuerpo, format="multipart")

    assert creado.status_code == 201, creado.data
    item = creado.data["items"][0]
    assert item["tiene_foto"] is True
    ruta_de_la_foto = f"/api/v1/items/{item['id']}/foto/"
    descarga = api_como(mina).get(ruta_de_la_foto)
    assert descarga.status_code == 200
    assert b"".join(descarga.streaming_content).startswith(b"\xff\xd8")  # JPEG
    assert api.get(ruta_de_la_foto).status_code == 401


def test_hu02_ca4_1_la_oficina_registra_y_el_solicitante_lo_ve_como_propio(api_como, oficina, mina):
    """CA4.1 y CA4.3. Dado un pedido registrado por la oficina, cuando el solicitante filtra los
    propios, entonces lo ve con sus mismas acciones."""
    registrar(api_como(oficina), usuario_solicitante=mina.pk, canal="LLAMADA")

    respuesta = api_como(mina).get(PEDIDOS, {"mios": "true"})

    (pedido,) = respuesta.data["results"]
    assert (pedido["es_propio"], pedido["canal"], pedido["estado"]) == (True, "LLAMADA", "LEIDO")
    detalle = api_como(mina).get(f"{PEDIDOS}{pedido['codigo']}/").data
    assert detalle["acciones"]["puede_agregar_items"] is True


def test_hu02_ca4_4_la_oficina_sin_canal_recibe_400(api_como, oficina, mina):
    """CA4.4. Dado un pedido de la oficina sin canal, cuando se envía, entonces responde 400."""
    respuesta = api_como(oficina).post(
        PEDIDOS, cuerpo_de_pedido(usuario_solicitante=mina.pk), format="json"
    )

    assert (respuesta.status_code, respuesta.data["campo"]) == (400, "canal")


def test_hu02_ca1_1_solo_mina_y_oficina_registran(api, api_como, administrador):
    """CG1. Dado alguien sin permiso, cuando intenta registrar, entonces 401 o 403."""
    assert api.post(PEDIDOS, {}, format="json").status_code == 401
    assert api_como(administrador).post(PEDIDOS, {}, format="json").status_code == 403


def test_hu02_ca8_1_la_mina_ve_todos_y_puede_filtrar_los_propios(api_como, mina):
    """CA8.1. Dado un usuario de mina, cuando abre los pedidos, entonces ve todos, con código,
    fecha, solicitante, estado y resumen, y puede ver solo los propios."""
    ajeno = PedidoFactory()
    PedidoItemFactory(pedido=ajeno, descripcion="Abrazadera")
    propio = registrar(api_como(mina))

    todos = api_como(mina).get(PEDIDOS).data["results"]
    propios = api_como(mina).get(PEDIDOS, {"mios": "true"}).data["results"]

    assert {pedido["codigo"] for pedido in todos} == {ajeno.codigo, propio["codigo"]}
    assert [pedido["codigo"] for pedido in propios] == [propio["codigo"]]
    resumen = next(pedido for pedido in todos if pedido["codigo"] == ajeno.codigo)
    assert (resumen["cantidad_items"], resumen["resumen_items"]) == (1, "Abrazadera")


@pytest.mark.parametrize("perfil", ["oficina", "administrador"])
def test_hu02_ca8_3_la_oficina_y_el_administrador_ven_todos(request, api_como, perfil):
    """CA8.3. Dado un usuario de oficina o el Administrador, cuando consulta, entonces ve todos."""
    PedidoFactory()
    PedidoFactory()

    respuesta = api_como(request.getfixturevalue(perfil)).get(PEDIDOS)

    assert respuesta.data["count"] == 2


def test_hu02_ca8_4_van_paginados_del_mas_reciente_al_mas_antiguo(api_como, mina):
    """CA8.4. Dado un listado extenso, cuando se consulta, entonces llega de 20 en 20, el más
    reciente primero."""
    creados = [PedidoFactory() for _ in range(21)]

    respuesta = api_como(mina).get(PEDIDOS)

    assert (respuesta.data["count"], len(respuesta.data["results"])) == (21, 20)
    assert respuesta.data["results"][0]["codigo"] == creados[-1].codigo


def test_hu02_ca8_1_se_filtra_por_estado_tipo_y_texto(api_como, mina):
    """CA8.1. Dada la lista, cuando se filtra por estado, tipo o texto, entonces quedan los que
    coinciden (W07)."""
    urgente = PedidoFactory(tipo="URGENTE", motivo_urgencia="x", estado="EN_ATENCION")
    PedidoItemFactory(pedido=urgente, descripcion="Teflón industrial")
    PedidoFactory()
    cliente = api_como(mina)

    for filtro in ({"estado": "EN_ATENCION"}, {"tipo": "URGENTE"}, {"buscar": "teflon"}):
        resultados = cliente.get(PEDIDOS, filtro).data["results"]
        assert [pedido["codigo"] for pedido in resultados] == [urgente.codigo], filtro


def test_hu02_ca8_2_el_detalle_muestra_cada_item_con_su_decision(api_como, mina, reloj):
    """CA8.2. Dado un pedido con ítems atendidos, cuando se abre, entonces muestra estado y
    decisión de cada uno (sustituto, fecha prevista)."""
    pedido = PedidoFactory()
    PedidoItemFactory(
        pedido=pedido,
        estado=PedidoItem.POSTERGADO,
        motivo_postergacion="Sin stock",
        fecha_prevista=reloj.ahora().date(),
    )
    PedidoItemFactory(pedido=pedido, estado=PedidoItem.EN_ALMACEN, descripcion_reemplazo="De 14")

    detalle = api_como(mina).get(f"{PEDIDOS}{pedido.codigo}/").data

    postergado, reemplazado = detalle["items"]
    assert (postergado["numero"], postergado["motivo_postergacion"]) == (1, "Sin stock")
    assert postergado["fecha_prevista"] == "2026-12-18"
    assert reemplazado["descripcion_reemplazo"] == "De 14"


def test_hu02_ca5_1_edita_con_patch_y_la_version_vieja_da_409(api_como, mina):
    """CA5.1. Dado un ítem sin leer, cuando el solicitante lo edita, entonces 200; con una versión
    anterior, 409."""
    cliente = api_como(mina)
    pedido = registrar(cliente)
    item = pedido["items"][0]
    ruta = f"/api/v1/items/{item['id']}/"

    primero = cliente.patch(ruta, {"cantidad": "5", "version": item["version"]}, format="json")
    viejo = cliente.patch(ruta, {"cantidad": "9", "version": item["version"]}, format="json")

    assert (primero.status_code, primero.data["cantidad"]) == (200, "5.000")
    assert (viejo.status_code, viejo.data["error"]) == (409, "ConflictoVersion")


def test_hu02_ca5_1_otro_usuario_de_mina_no_edita(api_como, mina):
    """CA5.1. Dado otro usuario de la unidad minera, cuando intenta editar, entonces 403."""
    pedido = registrar(api_como(mina))
    item = pedido["items"][0]

    respuesta = api_como(SolicitanteFactory()).patch(
        f"/api/v1/items/{item['id']}/", {"cantidad": "5", "version": 1}, format="json"
    )

    assert respuesta.status_code == 403


def test_hu02_ca5_3_agrega_items_a_su_pedido(api_como, mina):
    """CA5.3. Dado un pedido abierto, cuando el solicitante agrega un ítem, entonces 201."""
    cliente = api_como(mina)
    pedido = registrar(cliente)
    item_nuevo = cuerpo_de_pedido()["items"][0] | {"descripcion": "Teflón"}

    respuesta = cliente.post(
        f"{PEDIDOS}{pedido['codigo']}/agregar-items/", {"items": [item_nuevo]}, format="json"
    )

    assert respuesta.status_code == 201, respuesta.data
    assert [item["descripcion"] for item in respuesta.data["items"]][-1] == "Teflón"


def test_hu02_ca6_5_solo_solicitante_registrador_o_administrador_anulan(
    api_como, mina, administrador
):
    """CA6.5. Dado otro usuario de la unidad minera, cuando intenta anular, entonces 403; el
    Administrador sí puede."""
    pedido = registrar(api_como(mina))
    cuerpo = {"motivo": "Se suspendió", "version": pedido["version"]}
    ruta = f"{PEDIDOS}{pedido['codigo']}/anular/"

    ajeno = api_como(SolicitanteFactory()).post(ruta, cuerpo, format="json")
    del_administrador = api_como(administrador).post(ruta, cuerpo, format="json")

    assert ajeno.status_code == 403
    assert (del_administrador.status_code, del_administrador.data["estado"]) == (200, "ANULADO")


def test_hu02_ca6_2_anular_un_item_despachado_da_409(api_como, mina):
    """CA6.2. Dado un ítem despachado, cuando se anula, entonces 409."""
    pedido = PedidoFactory(usuario_solicitante=mina)
    item = PedidoItemFactory(pedido=pedido, estado=PedidoItem.DESPACHADO)

    respuesta = api_como(mina).post(
        f"/api/v1/items/{item.pk}/anular/", {"motivo": "x", "version": 1}, format="json"
    )

    assert (respuesta.status_code, respuesta.data["error"]) == (409, "TransicionNoPermitida")


def test_hu02_ca7_1_la_mina_responde_una_consulta(api_como, mina, oficina):
    """CA7.1. Dado un ítem en consulta, cuando la unidad minera responde, entonces 200 y vuelve a
    REGISTRADO; la oficina no puede responder (403)."""
    item = ConsultaItemFactory().pedido_item
    ruta = f"/api/v1/items/{item.pk}/responder/"
    cuerpo = {"respuesta": "Sirve de 14", "version": 1}

    de_la_oficina = api_como(oficina).post(ruta, cuerpo, format="json")
    de_la_mina = api_como(mina).post(ruta, cuerpo, format="json")

    assert de_la_oficina.status_code == 403
    assert (de_la_mina.status_code, de_la_mina.data["estado"]) == (200, "REGISTRADO")


def test_hu02_ca6_6_la_linea_de_tiempo_cuenta_lo_que_paso(api_como, mina):
    """CA6.6 y CU-09.2. Dado un pedido con un ítem anulado, cuando se abre su línea de tiempo,
    entonces muestra el envío y la anulación con motivo, autor y fecha."""
    cliente = api_como(mina)
    pedido = registrar(cliente)
    item = pedido["items"][0]
    cliente.post(
        f"/api/v1/items/{item['id']}/anular/",
        {"motivo": "Ya se consiguió", "version": item["version"]},
        format="json",
    )

    linea = cliente.get(f"{PEDIDOS}{pedido['codigo']}/historial/").data["results"]
    del_item = cliente.get(f"/api/v1/items/{item['id']}/historial/").data["results"]

    assert [(fila["tipo"], fila["estado"]) for fila in linea] == [
        ("PEDIDO", "ANULADO"),
        ("ITEM", "ANULADO"),
        ("PEDIDO", "ENVIADO"),
    ]
    assert linea[1]["comentario"] == "Ya se consiguió"
    assert linea[1]["usuario_nombre"] == mina.nombre_completo
    assert [fila["evento"] for fila in del_item] == ["anular", "registrar"]


def test_hu09_ca1_1_los_pedidos_quedan_en_la_auditoria(api_como, mina, administrador):
    """HU09 CA1.1. Dado un pedido registrado y anulado, cuando el Administrador revisa la
    auditoría, entonces están con su código."""
    pedido = registrar(api_como(mina))
    api_como(mina).post(
        f"{PEDIDOS}{pedido['codigo']}/anular/",
        {"motivo": "x", "version": pedido["version"]},
        format="json",
    )

    eventos = (
        api_como(administrador)
        .get("/api/v1/auditoria/", {"buscar": pedido["codigo"]})
        .data["results"]
    )

    assert {(evento["entidad"], evento["accion"]) for evento in eventos} >= {
        ("pedido", "CREAR"),
        ("pedido", "ANULAR"),
    }


def test_hu02_ca7_1_el_inicio_ve_las_consultas_pendientes(api_como, mina):
    """CA7.1. Dada una consulta sin responder, cuando la mina pide las pendientes, entonces ve la
    pregunta y puede responderla."""
    consulta = ConsultaItemFactory()
    PedidoItemFactory()  # otro pedido sin preguntas

    respuesta = api_como(mina).get(PEDIDOS, {"con_consulta": "true"})

    (pedido,) = respuesta.data["results"]
    (pendiente,) = pedido["consultas_pendientes"]
    assert (pendiente["item_id"], pendiente["pregunta"]) == (
        consulta.pedido_item_id,
        "¿Sirve de 14 pulgadas?",
    )


def test_hu02_ca8_1_los_pedidos_en_curso_excluyen_cerrados_y_anulados(api_como, mina):
    """CA8.1. Dados pedidos cerrados y anulados, cuando se piden los que están en curso, entonces
    no aparecen (W02)."""
    en_curso = PedidoFactory()
    PedidoFactory(estado="CERRADO")
    PedidoFactory(estado="ANULADO")

    respuesta = api_como(mina).get(PEDIDOS, {"en_curso": "1"})  # como lo manda la app

    assert [pedido["codigo"] for pedido in respuesta.data["results"]] == [en_curso.codigo]
