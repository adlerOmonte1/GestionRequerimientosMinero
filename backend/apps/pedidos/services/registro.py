"""Registrar un pedido · HU02 · CU-02.1, CU-02.3 y CU-02.4 · RF05 a RF09, RN18, RN20.

Secuencia: docs/modulos/M02-registro-pedidos/diagramas/secuencia/CU-02.1-* y CU-02.4-*

El mismo envío puede llegar dos veces (señal cortada, borrador reenviado): el `uuid_cliente` que
crea el teléfono hace que el pedido quede una sola vez y se devuelva el mismo (CA3.3).
"""

from django.db import IntegrityError, transaction
from django.utils import timezone

from apps.pedidos.models import Pedido, PedidoLectura
from apps.pedidos.repositories import PedidoRepositorio
from common.correlativo import generar_codigo
from common.eventos import Accion, PublicadorEventos, publicador_global
from common.excepciones import ValidacionNegocio
from common.permisos import OFICINA
from common.reloj import Reloj, reloj_del_sistema
from common.validadores import limpiar_texto

from ._items import crear_item
from .estado_pedido import recalcular_estado_del_pedido
from .eventos import evento_de_pedido
from .historial import registrar_cambio_de_pedido
from .validadores import MENSAJE_FECHA, MENSAJE_MOTIVO_URGENCIA, validar_items

MENSAJE_SOLICITANTE = "Elija a la persona que hace el pedido."
MENSAJE_SOLICITANTE_PROPIO = "El solicitante debe ser otra persona."
MENSAJE_SOLICITANTE_INACTIVO = "Ese usuario está desactivado."
MENSAJE_CANAL = "Indique cómo llegó el pedido: llamada o mensajería."
MENSAJE_IDENTIFICADOR_USADO = "Ese identificador de envío ya se usó."


def _entregar_existente(pedido: Pedido, autor) -> Pedido:
    """CA3.3. Solo quien lo envió recibe el pedido que ya existe."""
    if pedido.usuario_registro_id != autor.pk:
        raise ValidacionNegocio(MENSAJE_IDENTIFICADOR_USADO, campo="uuid_cliente")
    return pedido


def _resolver_solicitante(pedido_nuevo: dict, autor) -> tuple[object, str]:
    """CU-02.4 CA4.4. La oficina elige solicitante y canal; la unidad minera pide por sí misma."""
    if not autor.tiene_rol(OFICINA):
        return autor, Pedido.SISTEMA
    solicitante = pedido_nuevo.get("usuario_solicitante")
    if solicitante is None:
        raise ValidacionNegocio(MENSAJE_SOLICITANTE, campo="usuario_solicitante")
    if solicitante.pk == autor.pk:
        raise ValidacionNegocio(MENSAJE_SOLICITANTE_PROPIO, campo="usuario_solicitante")
    if not solicitante.is_active:
        raise ValidacionNegocio(MENSAJE_SOLICITANTE_INACTIVO, campo="usuario_solicitante")
    canal = pedido_nuevo.get("canal")
    if canal not in (Pedido.LLAMADA, Pedido.MENSAJERIA):
        raise ValidacionNegocio(MENSAJE_CANAL, campo="canal")
    return solicitante, canal


def _validar_cabecera(pedido_nuevo: dict, autor, reloj: Reloj) -> dict:
    """CA1.3 y CA1.4. La fecha se compara con el día en que se llenó el pedido (un borrador
    puede enviarse días después), como la restricción ck_pedido_02 del D07."""
    llenado = pedido_nuevo.get("fecha_hora_dispositivo") or reloj.ahora()
    llenado = min(llenado, reloj.ahora())  # un teléfono adelantado no inventa fechas futuras
    motivo_urgencia = limpiar_texto(pedido_nuevo.get("motivo_urgencia"))
    if pedido_nuevo["tipo"] == Pedido.URGENTE and motivo_urgencia is None:
        raise ValidacionNegocio(MENSAJE_MOTIVO_URGENCIA, campo="motivo_urgencia")
    if pedido_nuevo["fecha_necesaria"] < timezone.localdate(llenado):  # el día en Lima (CG7)
        raise ValidacionNegocio(MENSAJE_FECHA, campo="fecha_necesaria")
    solicitante, canal = _resolver_solicitante(pedido_nuevo, autor)
    return {
        "uuid_cliente": pedido_nuevo["uuid_cliente"],
        "tipo": pedido_nuevo["tipo"],
        "fecha_necesaria": pedido_nuevo["fecha_necesaria"],
        "fecha_hora_dispositivo": llenado,
        "frente_area": pedido_nuevo.get("frente_area"),
        "motivo_urgencia": motivo_urgencia if pedido_nuevo["tipo"] == Pedido.URGENTE else None,
        "observacion": limpiar_texto(pedido_nuevo.get("observacion")),
        "usuario_solicitante": solicitante,
        "canal": canal,
    }


def _guardar_pedido(cabecera: dict, items: list, autor, momento, publicador) -> Pedido:
    pedido = Pedido.objects.create(
        codigo=generar_codigo("PED", momento), usuario_registro=autor, **cabecera
    )
    registrar_cambio_de_pedido(pedido, None, autor)
    for item_limpio in items:
        crear_item(pedido, item_limpio, autor, publicador)
    if autor.tiene_rol(OFICINA):  # CA4.2 y RN20: nace leído por quien lo registró
        PedidoLectura.objects.create(pedido=pedido, usuario=autor)
        recalcular_estado_del_pedido(pedido, autor, momento)
    publicador.publicar(
        evento_de_pedido(
            "PedidoRegistrado",
            Accion.CREAR,
            pedido,
            autor,
            hechos={
                "solicitante_nombre": pedido.usuario_solicitante.nombre_completo,
                "motivo_urgencia": pedido.motivo_urgencia,
                "cantidad_de_items": len(items),
                "fecha_necesaria": pedido.fecha_necesaria,
            },
            valores_nuevos={
                "tipo": pedido.tipo,
                "fecha_necesaria": pedido.fecha_necesaria.isoformat(),
                "canal": pedido.canal,
                "solicitante": pedido.usuario_solicitante.nombre_completo,
                "items": len(items),
            },
        )
    )
    return pedido


def registrar_pedido(
    pedido_nuevo: dict,
    autor,
    *,
    publicador: PublicadorEventos = publicador_global,
    reloj: Reloj = reloj_del_sistema,
) -> tuple[Pedido, bool]:
    """CU-02.1 CA1.1 a CA1.5, CU-02.3 CA3.3 y CU-02.4. Devuelve (pedido, creado)."""
    existente = PedidoRepositorio.obtener_por_uuid(pedido_nuevo["uuid_cliente"])
    if existente is not None:
        return _entregar_existente(existente, autor), False
    cabecera = _validar_cabecera(pedido_nuevo, autor, reloj)
    items = validar_items(pedido_nuevo.get("items"))

    try:
        with transaction.atomic():
            pedido = _guardar_pedido(cabecera, items, autor, reloj.ahora(), publicador)
    except IntegrityError:
        # Dos envíos a la vez del mismo borrador: el segundo encuentra el ya creado.
        existente = PedidoRepositorio.obtener_por_uuid(pedido_nuevo["uuid_cliente"])
        if existente is None:
            raise
        return _entregar_existente(existente, autor), False
    return pedido, True
