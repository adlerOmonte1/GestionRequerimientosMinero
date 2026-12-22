"""El envío por Web Push y sus reintentos · HU08 · CU-08.1 · D06 §12.1."""

import json
from datetime import timedelta
from io import StringIO

import pytest
from django.core.management import call_command
from django.utils import timezone
from pywebpush import WebPushException

from apps.notificaciones.models import Notificacion, SuscripcionPush
from apps.notificaciones.services import push
from common.reloj import RelojFijo

pytestmark = pytest.mark.django_db


@pytest.fixture
def aviso(oficina):
    return Notificacion.objects.create(
        usuario_destino=oficina,
        tipo=Notificacion.PEDIDO_NUEVO,
        titulo="Pedido nuevo",
        mensaje="1 ítem",
        enlace="/pedidos/PED-2026-00001",
    )


@pytest.fixture
def navegador(oficina):
    return SuscripcionPush.objects.create(
        usuario=oficina,
        endpoint="https://push.ejemplo.pe/abc",
        clave_p256dh="p",
        clave_auth="a",
    )


def entrega_que_falla(suscripcion, contenido):
    raise ConnectionError("sin red")


def test_hu08_ca1_1_el_aviso_entregado_queda_enviado(aviso, navegador):
    """CA1.1. El aviso llega a cada navegador de la persona."""
    entregados = []

    def anotar(suscripcion, contenido):
        entregados.append(json.loads(contenido))

    push.enviar_avisos([aviso.pk], entregar=anotar)

    aviso.refresh_from_db()
    navegador.refresh_from_db()
    assert aviso.estado_envio == Notificacion.ENVIADA
    assert aviso.fecha_envio is not None
    assert navegador.fecha_ultimo_envio is not None
    assert entregados[0]["notification"]["title"] == "Pedido nuevo"


def test_hu08_ca1_5_el_push_dice_que_registro_abrir(aviso):
    """CA1.5. Al tocar el aviso se abre el registro correspondiente."""
    contenido = json.loads(push.escribir_contenido(aviso))

    al_tocar = contenido["notification"]["data"]["onActionClick"]["default"]
    assert al_tocar == {
        "operation": "navigateLastFocusedOrOpen",
        "url": "/pedidos/PED-2026-00001",
    }


def test_hu08_ca2_4_sin_navegadores_queda_solo_en_la_bandeja(aviso):
    """CA2.4. Sin suscripción no hay envío ni reintentos."""
    push.enviar_avisos([aviso.pk], entregar=entrega_que_falla)

    aviso.refresh_from_db()
    assert aviso.estado_envio == Notificacion.SIN_SUSCRIPCION
    assert aviso.intentos == 0


def test_hu08_ca1_1_una_suscripcion_caducada_se_desactiva(aviso, navegador):
    """CA1.1. Si el servicio push dice que el navegador ya no existe, no se vuelve a usar."""

    def caducada(suscripcion, contenido):
        raise push.SuscripcionCaducadaError

    push.enviar_avisos([aviso.pk], entregar=caducada)

    aviso.refresh_from_db()
    navegador.refresh_from_db()
    assert navegador.activo is False
    assert aviso.estado_envio == Notificacion.SIN_SUSCRIPCION


def test_hu08_ca1_1_un_envio_fallido_se_reintenta_tres_veces(aviso, navegador):
    """CA1.1. Ante otra falla queda pendiente y el cron reintenta hasta tres veces."""
    despues = RelojFijo(timezone.now() + timedelta(minutes=5))
    push.enviar_avisos([aviso.pk], entregar=entrega_que_falla)
    estados = []

    for _ in range(3):
        aviso.refresh_from_db()
        estados.append(aviso.estado_envio)
        push.reintentar_envios(entregar=entrega_que_falla, reloj=despues)

    aviso.refresh_from_db()
    assert estados == [Notificacion.PENDIENTE] * 3
    assert aviso.intentos == 4
    assert aviso.estado_envio == Notificacion.FALLIDA
    assert push.reintentar_envios(entregar=entrega_que_falla, reloj=despues) == 0


def test_hu08_ca1_1_el_cron_no_toca_lo_recien_creado(aviso, navegador):
    """CA1.1. Lo recién creado lo está enviando la propia operación."""
    assert push.reintentar_envios(entregar=entrega_que_falla) == 0


def test_hu08_ca1_1_el_comando_reintentar_push_dice_cuantos(aviso):
    """CA1.1. El cron muestra cuántos avisos reintentó."""
    salida = StringIO()

    call_command("reintentar_push", stdout=salida)

    assert salida.getvalue() == "Avisos reintentados: 0\n"


@pytest.mark.parametrize("codigo", [404, 410])
def test_hu08_ca1_1_404_y_410_significan_caducada(monkeypatch, navegador, codigo):
    """CA1.1. El servicio push responde 404 o 410 cuando el navegador ya no existe."""

    def responder(**opciones):
        respuesta = type("Respuesta", (), {"status_code": codigo})()
        raise WebPushException("fallo", response=respuesta)

    monkeypatch.setattr(push, "webpush", responder)

    with pytest.raises(push.SuscripcionCaducadaError):
        push.entregar_por_web_push(navegador, "{}")


def test_hu08_ca1_1_otra_respuesta_de_error_queda_para_reintentar(monkeypatch, navegador):
    """CA1.1. Cualquier otro error no desactiva la suscripción."""

    def responder(**opciones):
        raise WebPushException("fallo", response=type("R", (), {"status_code": 500})())

    monkeypatch.setattr(push, "webpush", responder)

    with pytest.raises(WebPushException):
        push.entregar_por_web_push(navegador, "{}")


def test_hu08_ca1_1_las_claves_generadas_sirven_para_firmar():
    """CA1.1. El comando entrega un par de claves VAPID para el .env."""
    salida = StringIO()

    call_command("generar_claves_vapid", stdout=salida)

    claves = dict(linea.split("=", 1) for linea in salida.getvalue().splitlines())
    assert len(claves["VAPID_PRIVATE_KEY"]) == 43  # 32 bytes en base64 sin relleno
    assert len(claves["VAPID_PUBLIC_KEY"]) == 87  # punto sin comprimir, 65 bytes
    assert claves["VAPID_PUBLIC_KEY"].startswith("B")
