"""Verificación complementaria de los criterios que ninguna prueba del repositorio cita
(anexos de documentación, 30/12/2026). Recorre la API de punta a punta. Es temporal: se copia a
docs/anexos/evidencias/ y se borra de aquí."""

import uuid

import pytest

from apps.catalogos.models import MotivoNoEnvio, UnidadMedida

from .conftest import SALIDA


@pytest.fixture
def pedido(api_como, mina):
    """Un pedido de la unidad minera con `n` ítems, creado por la API."""

    def _crear(cantidades=("10",), como=None, **cambios):
        unidad = UnidadMedida.objects.order_by("id").first().pk
        cuerpo = {
            "uuid_cliente": str(uuid.uuid4()),
            "tipo": "REGULAR",
            "fecha_necesaria": "2027-01-15",
            "items": [
                {"descripcion": f"Item {i}", "cantidad": c, "unidad_medida": unidad}
                for i, c in enumerate(cantidades, start=1)
            ],
        }
        cuerpo.update(cambios)
        respuesta = api_como(como or mina).post("/api/v1/pedidos/", cuerpo, format="json")
        assert respuesta.status_code == 201, respuesta.json()
        return respuesta.json()

    return _crear


def ver(api_como, usuario, codigo):
    return api_como(usuario).get(f"/api/v1/pedidos/{codigo}/").json()


def decidir(api_como, oficina, item_id, version, **cuerpo):
    cuerpo.setdefault("responsables", [oficina.pk])
    cuerpo["version"] = version
    respuesta = api_como(oficina).post(f"/api/v1/items/{item_id}/decidir/", cuerpo, format="json")
    assert respuesta.status_code == 200, respuesta.json()
    return respuesta


def despachar_por_api(api_como, oficina, vehiculo, lineas=(), equipos=()):
    cuerpo = {
        "sentido": "HACIA_MINA",
        "vehiculo": vehiculo.pk,
        "fecha_hora_salida": SALIDA.isoformat(),
        "items": [{"pedido_item_id": i, "cantidad_enviada": c} for i, c in lineas],
        "equipos": list(equipos),
    }
    respuesta = api_como(oficina).post("/api/v1/despachos/", cuerpo, format="json")
    assert respuesta.status_code == 201, respuesta.json()
    return respuesta.json()


def recibir_por_api(api_como, mina, despacho, lineas):
    """`lineas`: [(id de la línea, cantidad, estado, comentario)]."""
    cuerpo = {
        "version": despacho["version"],
        "lineas": [
            {"detalle": d, "cantidad_recibida": c, "estado_recepcion": e, "comentario": m}
            for d, c, e, m in lineas
        ],
    }
    ruta = f"/api/v1/despachos/{despacho['codigo']}/recepcion/"
    respuesta = api_como(mina).post(ruta, cuerpo, format="json")
    assert respuesta.status_code == 200, respuesta.json()
    return respuesta.json()


def test_hu02_ca4_3_el_solicitante_ve_como_propio_lo_que_registro_la_oficina(
    api_como, mina, oficina, pedido
):
    """HU02 CA4.3."""
    propio = pedido()
    de_oficina = pedido(como=oficina, usuario_solicitante=mina.pk, canal="LLAMADA")

    visto = ver(api_como, mina, de_oficina["codigo"])
    # El de la oficina nace leído (CA4.2): se compara con el propio ya leído.
    assert visto["items"][0]["acciones"]["puede_editar"] is False
    assert propio["items"][0]["acciones"]["puede_editar"] is True
    api_como(oficina).post(f"/api/v1/pedidos/{propio['codigo']}/leido/")

    assert visto["es_propio"] is True
    assert visto["acciones"] == ver(api_como, mina, propio["codigo"])["acciones"]
    assert (
        visto["items"][0]["acciones"]
        == ver(api_como, mina, propio["codigo"])["items"][0]["acciones"]
    )


def test_hu03_ca2_3_la_mina_ve_que_fue_leido_y_a_que_hora(api_como, mina, oficina, pedido):
    """HU03 CA2.3."""
    codigo = pedido()["codigo"]
    api_como(oficina).post(f"/api/v1/pedidos/{codigo}/leido/")

    visto = ver(api_como, mina, codigo)

    assert visto["estado"] == "LEIDO"
    assert visto["lectura"]["nombre"] == oficina.nombre_completo
    assert visto["lectura"]["fecha_hora"]


def test_hu04_ca1_6_el_item_decidido_deja_de_estar_pendiente(api_como, mina, oficina, pedido):
    """HU04 CA1.6."""
    creado = pedido(("5",))
    item = creado["items"][0]
    decidir(api_como, oficina, item["id"], item["version"], opcion="COMPRAR")

    visto = ver(api_como, oficina, creado["codigo"])["items"][0]

    assert visto["estado"] == "POR_COMPRAR"
    assert "decidir" not in visto["acciones"]


def test_hu04_ca4_2_y_ca4_4_las_dos_lineas_de_una_atencion_parcial(api_como, mina, oficina, pedido):
    """HU04 CA4.2 y CA4.4."""
    creado = pedido(("10",))
    item = creado["items"][0]
    decidir(
        api_como,
        oficina,
        item["id"],
        item["version"],
        opcion="PARCIAL",
        partes=[
            {"cantidad": "6", "opcion": "STOCK", "responsables": [oficina.pk]},
            {"cantidad": "4", "opcion": "COMPRAR", "responsables": [oficina.pk]},
        ],
    )

    primera, segunda = ver(api_como, mina, creado["codigo"])["items"]

    assert (primera["cantidad"], primera["estado"]) == ("6.000", "EN_ALMACEN")
    assert (segunda["cantidad"], segunda["estado"]) == ("4.000", "POR_COMPRAR")
    assert primera["numeros_derivados"] == [segunda["numero"]]
    assert segunda["numero_origen"] == primera["numero"]


def test_hu04_ca8_1_y_ca8_4_estado_calculado_con_items_anulados(api_como, mina, oficina, pedido):
    """HU04 CA8.1 (parte del estado; el resumen se ve en la W08) y CA8.4."""
    creado = pedido(("1", "1"))
    primero, segundo = creado["items"]
    respuesta = api_como(mina).post(
        f"/api/v1/items/{primero['id']}/anular/",
        {"motivo": "Ya no se necesita", "version": primero["version"]},
        format="json",
    )
    assert respuesta.status_code == 200, respuesta.json()
    assert ver(api_como, mina, creado["codigo"])["estado"] == "ENVIADO"

    api_como(mina).post(
        f"/api/v1/items/{segundo['id']}/anular/",
        {"motivo": "Ya no se necesita", "version": segundo["version"]},
        format="json",
    )
    assert ver(api_como, mina, creado["codigo"])["estado"] == "ANULADO"


def test_hu05_ca3_2_la_guia_mantiene_el_codigo_y_refleja_los_cambios(
    api_como, oficina, vehiculo, item
):
    """HU05 CA3.2."""
    despacho = despachar_por_api(api_como, oficina, vehiculo, [(item.pk, "6")])
    ruta = f"/api/v1/despachos/{despacho['codigo']}/guia/"
    antes = api_como(oficina).get(ruta).json()

    cambio = api_como(oficina).post(
        f"/api/v1/despachos/{despacho['codigo']}/confirmar-salida/",
        {"version": despacho["version"], "fecha_hora_salida": "2026-12-19T12:30:00Z"},
        format="json",
    )
    assert cambio.status_code == 200, cambio.json()
    despues = api_como(oficina).get(ruta).json()

    assert despues["codigo"] == antes["codigo"]
    assert despues["fecha_hora_salida"] != antes["fecha_hora_salida"]


def test_hu05_ca4_3_la_llegada_es_la_de_la_primera_recepcion(
    api_como, mina, oficina, vehiculo, crear_item
):
    """HU05 CA4.3."""
    lineas = [(crear_item("5").pk, "5"), (crear_item("5").pk, "5")]
    despacho = despachar_por_api(api_como, oficina, vehiculo, lineas)
    primera, segunda = despacho["lineas"]

    tras_la_primera = recibir_por_api(
        api_como, mina, despacho, [(primera["id"], "5", "CONFORME", None)]
    )
    llegada = tras_la_primera["fecha_hora_llegada"]
    tras_la_segunda = recibir_por_api(
        api_como, mina, tras_la_primera, [(segunda["id"], "5", "CONFORME", None)]
    )

    assert llegada is not None
    assert tras_la_segunda["fecha_hora_llegada"] == llegada


def test_hu06_ca2_2_y_hu09_ca2_3_el_faltante_se_decide_de_nuevo_y_guarda_su_historia(
    api_como, mina, oficina, vehiculo, pedido
):
    """HU06 CA2.2 y HU09 CA2.3 (reevaluación)."""
    creado = pedido(("5",))
    item = creado["items"][0]
    decidir(api_como, oficina, item["id"], item["version"], opcion="STOCK")
    despacho = despachar_por_api(api_como, oficina, vehiculo, [(item["id"], "5")])
    recibir_por_api(
        api_como, mina, despacho, [(despacho["lineas"][0]["id"], "0", "FALTANTE", "No llego")]
    )

    faltante = ver(api_como, oficina, creado["codigo"])["items"][0]
    assert faltante["estado"] == "FALTANTE"
    decidir(api_como, oficina, item["id"], faltante["version"], opcion="COMPRAR")

    visto = ver(api_como, oficina, creado["codigo"])["items"][0]
    historial = api_como(oficina).get(f"/api/v1/items/{item['id']}/historial/").json()["results"]
    texto = str(historial)

    assert visto["estado"] == "POR_COMPRAR"
    assert despacho["codigo"] in texto
    assert "FALTANTE" in texto and "REGISTRADO" in texto


def test_hu06_ca2_3_el_solicitante_anula_el_faltante_que_ya_no_necesita(
    api_como, mina, oficina, vehiculo, pedido
):
    """HU06 CA2.3."""
    creado = pedido(("5",))
    item = creado["items"][0]
    decidir(api_como, oficina, item["id"], item["version"], opcion="STOCK")
    despacho = despachar_por_api(api_como, oficina, vehiculo, [(item["id"], "5")])
    recibir_por_api(
        api_como, mina, despacho, [(despacho["lineas"][0]["id"], "0", "FALTANTE", "No llego")]
    )
    faltante = ver(api_como, mina, creado["codigo"])["items"][0]

    respuesta = api_como(mina).post(
        f"/api/v1/items/{item['id']}/anular/",
        {"motivo": "Ya no se necesita", "version": faltante["version"]},
        format="json",
    )

    assert respuesta.status_code == 200, respuesta.json()
    assert ver(api_como, mina, creado["codigo"])["items"][0]["estado"] == "ANULADO"
    pendientes = api_como(oficina).get("/api/v1/items/?estado=FALTANTE").json()["results"]
    assert pendientes == []


def test_hu07_ca4_6_la_guia_lista_el_equipo_con_el_codigo_de_su_orden(
    api_como, oficina, vehiculo, orden_en_almacen
):
    """HU07 CA4.6."""
    despacho = despachar_por_api(api_como, oficina, vehiculo, equipos=[orden_en_almacen.codigo])

    guia = api_como(oficina).get(f"/api/v1/despachos/{despacho['codigo']}/guia/").json()

    assert orden_en_almacen.codigo in str(guia["equipos"])


def test_hu09_ca2_2_la_mina_ve_el_mismo_historial_que_la_oficina(api_como, mina, oficina, pedido):
    """HU09 CA2.2."""
    creado = pedido(("5",))
    item = creado["items"][0]
    decidir(api_como, oficina, item["id"], item["version"], opcion="COMPRAR")

    for ruta in (
        f"/api/v1/pedidos/{creado['codigo']}/historial/",
        f"/api/v1/items/{item['id']}/historial/",
    ):
        de_la_mina = api_como(mina).get(ruta).json()["results"]
        assert de_la_mina == api_como(oficina).get(ruta).json()["results"]
        assert de_la_mina


def test_hu09_ca2_3_el_historial_de_un_no_enviado_muestra_el_motivo(
    api_como, mina, oficina, pedido
):
    """HU09 CA2.3 (motivo de no envío)."""
    creado = pedido(("5",))
    item = creado["items"][0]
    motivo = MotivoNoEnvio.objects.order_by("id").first()
    decidir(
        api_como,
        oficina,
        item["id"],
        item["version"],
        opcion="NO_ENVIAR",
        motivo_no_envio=motivo.pk,
        comentario="Sin proveedor",
    )

    historial = api_como(mina).get(f"/api/v1/items/{item['id']}/historial/").json()["results"]

    assert motivo.nombre in str(historial)
    assert "Sin proveedor" in str(historial)
