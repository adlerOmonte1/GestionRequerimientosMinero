"""Qué avisos genera cada operación y para quién · HU08 · CU-08.1 (CA1.1 a CA1.5) y CU-08.3
(CA3.5)."""

import pytest

from apps.notificaciones.models import Notificacion
from apps.notificaciones.services.avisos import crear_avisos
from common.eventos import Accion, EventoDominio

from .conftest import listar_avisos

pytestmark = pytest.mark.django_db


def test_hu08_ca1_1_un_pedido_nuevo_avisa_a_toda_la_oficina(
    registrar_pedido, mina, oficina, otra_de_oficina
):
    """CA1.1. Dado un pedido nuevo, cuando se envía, entonces todo el personal de oficina recibe el
    aviso."""
    pedido = registrar_pedido(mina)

    for persona in (oficina, otra_de_oficina):
        [aviso] = listar_avisos(persona)
        assert aviso.tipo == Notificacion.PEDIDO_NUEVO
        assert aviso.titulo == f"Pedido nuevo {pedido['codigo']} · {mina.nombre_completo}"
        assert aviso.mensaje.startswith("1 ítem · se necesita el ")


def test_hu08_ca1_1_el_aviso_de_un_urgente_lo_dice(registrar_pedido, mina, oficina):
    """CA1.1. Si es urgente, el aviso lo indica."""
    registrar_pedido(mina, tipo="URGENTE", motivo_urgencia="Bomba de agua detenida")

    [aviso] = listar_avisos(oficina)
    assert aviso.tipo == Notificacion.PEDIDO_URGENTE
    assert aviso.titulo.startswith("Pedido urgente PED-")
    assert aviso.mensaje == "Bomba de agua detenida"


def test_hu08_ca1_1_el_envio_sale_al_confirmar_la_operacion(
    registrar_pedido, mina, oficina, django_capture_on_commit_callbacks
):
    """CA1.1. El aviso sale enseguida, pero solo si la operación quedó guardada (D06 §12.1)."""
    with django_capture_on_commit_callbacks(execute=True):
        registrar_pedido(mina)

    [aviso] = listar_avisos(oficina)
    assert aviso.estado_envio == Notificacion.SIN_SUSCRIPCION


def test_hu08_ca1_3_quien_registra_por_llamada_no_se_avisa_a_si_mismo(
    registrar_pedido, mina, oficina, otra_de_oficina
):
    """CA1.3. Dado el usuario que realizó la acción, entonces no se le notifica a sí mismo."""
    registrar_pedido(oficina, usuario_solicitante=mina.pk, canal="LLAMADA")

    assert listar_avisos(oficina) == []
    assert len(listar_avisos(otra_de_oficina)) == 1
    assert listar_avisos(mina) == []


def test_hu08_ca1_1_agregar_varios_items_genera_un_solo_aviso(
    api_como, registrar_pedido, mina, oficina
):
    """CA1.1. Los ítems que se agregan juntos se avisan una sola vez."""
    pedido = registrar_pedido(mina)
    unidad = pedido["items"][0]["unidad_medida"]
    nuevos = [
        {"descripcion": nombre, "cantidad": "1", "unidad_medida": unidad}
        for nombre in ("Teflón", "Cemento")
    ]

    respuesta = api_como(mina).post(
        f"/api/v1/pedidos/{pedido['codigo']}/agregar-items/", {"items": nuevos}, format="json"
    )

    assert respuesta.status_code == 201, respuesta.data
    aviso = listar_avisos(oficina)[-1]
    assert len(listar_avisos(oficina)) == 2
    assert aviso.titulo == f"Ítems nuevos en {pedido['codigo']}"
    assert aviso.mensaje == f"{mina.nombre_completo} agregó 2 ítems"


def test_hu08_ca1_2_la_asignacion_avisa_solo_al_responsable(
    registrar_pedido, decidir, mina, oficina, otra_de_oficina
):
    """CA1.2. Dada una asignación como responsable, entonces solo el implicado recibe el aviso."""
    pedido = registrar_pedido(mina)

    decidir(oficina, pedido, opcion="COMPRAR", responsables=[otra_de_oficina.pk])

    aviso = listar_avisos(otra_de_oficina)[-1]
    assert aviso.tipo == Notificacion.ASIGNACION
    assert aviso.titulo == f"Le asignaron Disco de corte · {pedido['codigo']}"
    assert listar_avisos(mina) == []


def test_hu08_ca1_2_al_cambiar_responsables_solo_se_avisa_a_los_nuevos(
    api_como, registrar_pedido, decidir, mina, oficina, otra_de_oficina, tercera_de_oficina
):
    """CA1.2. Quien ya estaba a cargo no recibe el aviso otra vez."""
    pedido = registrar_pedido(mina)
    decidir(oficina, pedido, opcion="COMPRAR", responsables=[otra_de_oficina.pk])

    respuesta = api_como(oficina).post(
        f"/api/v1/items/{pedido['items'][0]['id']}/asignar/",
        {"responsables": [otra_de_oficina.pk, tercera_de_oficina.pk], "version": 2},
        format="json",
    )

    assert respuesta.status_code == 200, respuesta.data
    assert len(listar_avisos(otra_de_oficina, tipo=Notificacion.ASIGNACION)) == 1
    [nuevo] = listar_avisos(tercera_de_oficina, tipo=Notificacion.ASIGNACION)
    assert nuevo.mensaje == f"{oficina.nombre_completo} le encargó este ítem"


def test_hu08_ca1_2_la_consulta_avisa_al_solicitante_y_la_respuesta_a_quien_pregunto(
    api_como, registrar_pedido, decidir, mina, oficina, otra_de_oficina
):
    """CA1.2. Dada una consulta o su respuesta, entonces solo los implicados reciben el aviso."""
    pedido = registrar_pedido(mina)

    decidir(oficina, pedido, opcion="CONSULTAR", pregunta="¿De 7 pulgadas?")
    [consulta] = listar_avisos(mina)
    respuesta = api_como(mina).post(
        f"/api/v1/items/{pedido['items'][0]['id']}/responder/",
        {"respuesta": "Norton, el de siempre", "version": 2},
        format="json",
    )

    assert respuesta.status_code == 200, respuesta.data
    assert consulta.tipo == Notificacion.CONSULTA
    assert consulta.mensaje == f"{oficina.nombre_completo}: «¿De 7 pulgadas?»"
    [contestada] = listar_avisos(oficina, tipo=Notificacion.RESPUESTA_CONSULTA)
    assert contestada.titulo == "Respuesta a su consulta · Disco de corte"
    assert contestada.mensaje == f"{mina.nombre_completo}: «Norton, el de siempre»"
    assert listar_avisos(otra_de_oficina, tipo=Notificacion.RESPUESTA_CONSULTA) == []


def test_hu08_ca1_2_el_no_envio_avisa_al_solicitante_con_el_motivo(
    api_como, registrar_pedido, decidir, mina, oficina
):
    """RF41. La decisión de no enviar avisa a quien pidió."""
    pedido = registrar_pedido(mina)
    motivo = api_como(oficina).get("/api/v1/catalogos/motivos-no-envio/").data["results"][0]

    decidir(oficina, pedido, opcion="NO_ENVIAR", motivo_no_envio=motivo["id"], comentario="x")

    [aviso] = listar_avisos(mina)
    assert aviso.tipo == Notificacion.NO_ENVIO
    assert aviso.titulo == f"No se enviará Disco de corte · {pedido['codigo']}"
    assert aviso.mensaje == motivo["nombre"]


def test_hu08_ca1_2_la_postergacion_avisa_al_solicitante_con_la_fecha(
    registrar_pedido, decidir, mina, oficina
):
    """RF41. La decisión de postergar avisa a quien pidió."""
    pedido = registrar_pedido(mina)

    decidir(
        oficina,
        pedido,
        opcion="POSTERGAR",
        motivo_postergacion="Sin stock",
        fecha_prevista="2099-03-05",
    )

    [aviso] = listar_avisos(mina)
    assert aviso.tipo == Notificacion.POSTERGACION
    assert aviso.mensaje == "Se prevé para el 05/03 · Sin stock"


def test_hu08_ca1_2_anular_un_item_avisa_a_sus_responsables(
    api_como, registrar_pedido, decidir, mina, oficina, otra_de_oficina
):
    """RF41. La anulación de un ítem con responsables les avisa."""
    pedido = registrar_pedido(mina)
    decidir(oficina, pedido, opcion="COMPRAR", responsables=[otra_de_oficina.pk])

    respuesta = api_como(mina).post(
        f"/api/v1/items/{pedido['items'][0]['id']}/anular/",
        {"motivo": "Ya no se necesita", "version": 2},
        format="json",
    )

    assert respuesta.status_code == 200, respuesta.data
    aviso = listar_avisos(otra_de_oficina)[-1]
    assert aviso.tipo == Notificacion.ANULACION_ITEM
    assert aviso.mensaje == f"{mina.nombre_completo} lo anuló: Ya no se necesita"
    assert listar_avisos(oficina, tipo=Notificacion.ANULACION_ITEM) == []


def test_hu08_ca1_5_el_aviso_lleva_al_pedido(registrar_pedido, mina, oficina):
    """CA1.5. Dada una notificación, cuando el usuario la toca, entonces se abre el registro."""
    pedido = registrar_pedido(mina)

    [aviso] = listar_avisos(oficina)
    assert aviso.enlace == f"/pedidos/{pedido['codigo']}"


def alerta_sin_leer(pedido_id: int, codigo: str, condicion: str = "SIN_LEER") -> EventoDominio:
    """Como la publica `alertas_por_plazo` desde `pedidos`."""
    return EventoDominio(
        nombre="AlertaPedido",
        accion=Accion.MODIFICAR,
        entidad="pedido",
        entidad_id=pedido_id,
        codigo_entidad=codigo,
        se_audita=False,
        para_avisar={
            "pedido_id": pedido_id,
            "urgente": False,
            "condicion": condicion,
            "items_sin_decidir": 2,
            "plazo_en_minutos": 180,
        },
    )


def test_hu08_ca3_5_la_misma_condicion_no_alerta_dos_veces(registrar_pedido, mina, oficina):
    """CA3.5. Dado un pedido que ya generó una alerta por una condición, cuando persiste, entonces
    no se genera una segunda alerta por la misma condición."""
    pedido = registrar_pedido(mina)
    registro = Notificacion.objects.get(usuario_destino=oficina).pedido_id

    crear_avisos(alerta_sin_leer(registro, pedido["codigo"]))
    crear_avisos(alerta_sin_leer(registro, pedido["codigo"]))
    crear_avisos(alerta_sin_leer(registro, pedido["codigo"], "SIN_DECISION"))

    alertas = listar_avisos(oficina, tipo=Notificacion.ALERTA_PLAZO)
    assert [alerta.titulo for alerta in alertas] == [
        f"Alerta: {pedido['codigo']} sigue sin leer",
        f"Alerta: {pedido['codigo']} sin decisión",
    ]
    assert alertas[0].mensaje == "Plazo regular de 3 h vencido"
    assert alertas[1].mensaje == "2 ítems sin decisión · Plazo regular de 3 h vencido"
