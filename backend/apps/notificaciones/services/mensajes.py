"""Qué se dice en cada aviso y a quién le toca · HU08 · CU-08.1 y CU-08.3 · FabricaMensajes del D08.

Cada evento que avisa tiene su función en `AVISOS`; un aviso nuevo (despacho, faltante,
mantenimiento) es una función más, sin tocar las otras. Los textos siguen la W25 del D05 y la
tabla «Quién recibe cada aviso» del CU-08.1.
"""

from collections.abc import Callable
from dataclasses import dataclass

from apps.notificaciones.models import Notificacion
from common.eventos import EventoDominio
from common.permisos import OFICINA

MAXIMO_DEL_TITULO = 120
MAXIMO_DEL_MENSAJE = 300

# Condiciones de la alerta por plazo (CU-08.3), como las publica `pedidos`.
SIN_LEER = "SIN_LEER"


@dataclass(frozen=True)
class Aviso:
    tipo: str
    titulo: str
    mensaje: str
    destinatarios_ids: list[int] | None = None  # None: toda la sede
    sede: str = OFICINA


def _recortar(texto: str, maximo: int) -> str:
    """('Manguera de alta presión', 10) → 'Manguera …'."""
    if len(texto) <= maximo:
        return texto
    return texto[: maximo - 1] + "…"


def _escribir_cantidad_de_items(cantidad: int) -> str:
    """1 → '1 ítem'; 3 → '3 ítems'."""
    if cantidad == 1:
        return "1 ítem"
    return f"{cantidad} ítems"


def _escribir_plazo(minutos: int) -> str:
    """30 → '30 min'; 180 → '3 h'; 90 → '1 h 30 min'."""
    horas, resto = divmod(minutos, 60)
    if horas == 0:
        return f"{resto} min"
    if resto == 0:
        return f"{horas} h"
    return f"{horas} h {resto} min"


def _tipo_de_pedido_nuevo(hechos: dict) -> str:
    """CA1.1: el aviso dice si es urgente."""
    return Notificacion.PEDIDO_URGENTE if hechos["urgente"] else Notificacion.PEDIDO_NUEVO


def _avisar_pedido_registrado(evento: EventoDominio) -> Aviso:
    hechos = evento.para_avisar
    clase = "urgente" if hechos["urgente"] else "nuevo"
    cantidad = _escribir_cantidad_de_items(hechos["cantidad_de_items"])
    resumen = f"{cantidad} · se necesita el {hechos['fecha_necesaria']:%d/%m}"
    return Aviso(
        tipo=_tipo_de_pedido_nuevo(hechos),
        titulo=f"Pedido {clase} {evento.codigo_entidad} · {hechos['solicitante_nombre']}",
        mensaje=hechos["motivo_urgencia"] or resumen,
    )


def _avisar_items_agregados(evento: EventoDominio) -> Aviso | None:
    """Solo el primer evento de la tanda trae `items_agregados`: un aviso por tanda."""
    hechos = evento.para_avisar
    if "items_agregados" not in hechos:
        return None
    cantidad = _escribir_cantidad_de_items(hechos["items_agregados"])
    return Aviso(
        tipo=_tipo_de_pedido_nuevo(hechos),
        titulo=f"Ítems nuevos en {evento.codigo_entidad}",
        mensaje=f"{hechos['autor_nombre']} agregó {cantidad}",
    )


def _avisar_asignacion(evento: EventoDominio, encargo: str) -> Aviso:
    hechos = evento.para_avisar
    return Aviso(
        tipo=Notificacion.ASIGNACION,
        titulo=f"Le asignaron {hechos['item_nombre']} · {evento.codigo_entidad}",
        mensaje=f"{hechos['autor_nombre']} {encargo}",
        destinatarios_ids=hechos["responsables_ids"],
    )


def _avisar_al_solicitante(evento: EventoDominio, tipo: str, titulo: str, mensaje: str) -> Aviso:
    hechos = evento.para_avisar
    return Aviso(
        tipo=tipo,
        titulo=f"{titulo} {hechos['item_nombre']} · {evento.codigo_entidad}",
        mensaje=mensaje,
        destinatarios_ids=[hechos["solicitante_id"]],
    )


def _avisar_decision(evento: EventoDominio) -> Aviso | None:
    """CU-04.1: a los responsables si hay que comprar o separar; si no, a quien pidió."""
    hechos = evento.para_avisar
    estado = hechos["estado"]
    if estado == "POR_COMPRAR":
        return _avisar_asignacion(evento, "le encargó comprarlo")
    if estado == "EN_ALMACEN":
        return _avisar_asignacion(evento, "le encargó separarlo del almacén")
    if estado == "EN_CONSULTA":
        pregunta = f"{hechos['autor_nombre']}: «{hechos['pregunta']}»"
        return _avisar_al_solicitante(evento, Notificacion.CONSULTA, "Consulta sobre", pregunta)
    if estado == "NO_ENVIADO":
        motivo = hechos["motivo_no_envio"]
        return _avisar_al_solicitante(evento, Notificacion.NO_ENVIO, "No se enviará", motivo)
    if estado == "POSTERGADO":
        fecha = f"Se prevé para el {hechos['fecha_prevista']:%d/%m} · "
        return _avisar_al_solicitante(
            evento,
            Notificacion.POSTERGACION,
            "Se postergó",
            fecha + hechos["motivo_postergacion"],
        )
    return None


def _avisar_cambio_de_responsables(evento: EventoDominio) -> Aviso:
    return _avisar_asignacion(evento, "le encargó este ítem")


def _avisar_respuesta(evento: EventoDominio) -> Aviso:
    hechos = evento.para_avisar
    return Aviso(
        tipo=Notificacion.RESPUESTA_CONSULTA,
        titulo=f"Respuesta a su consulta · {hechos['item_nombre']}",
        mensaje=f"{hechos['autor_nombre']}: «{hechos['respuesta']}»",
        destinatarios_ids=[hechos["consulta_de_id"]],
    )


def _avisar_anulacion(evento: EventoDominio, titulo: str) -> Aviso:
    hechos = evento.para_avisar
    return Aviso(
        tipo=Notificacion.ANULACION_ITEM,
        titulo=titulo,
        mensaje=f"{hechos['autor_nombre']} lo anuló: {evento.motivo}",
        destinatarios_ids=hechos["responsables_ids"],
    )


def _avisar_item_anulado(evento: EventoDominio) -> Aviso:
    titulo = f"Anulado: {evento.para_avisar['item_nombre']} · {evento.codigo_entidad}"
    return _avisar_anulacion(evento, titulo)


def _avisar_pedido_anulado(evento: EventoDominio) -> Aviso:
    return _avisar_anulacion(evento, f"Pedido {evento.codigo_entidad} anulado")


def _avisar_alerta(evento: EventoDominio) -> Aviso:
    """CU-08.3 CA3.1 a CA3.3. El título distingue la condición (CA3.5)."""
    hechos = evento.para_avisar
    clase = "urgente" if hechos["urgente"] else "regular"
    vencido = f"Plazo {clase} de {_escribir_plazo(hechos['plazo_en_minutos'])} vencido"
    if hechos["condicion"] == SIN_LEER:
        titulo = f"Alerta: {evento.codigo_entidad} sigue sin leer"
        mensaje = vencido
    else:
        titulo = f"Alerta: {evento.codigo_entidad} sin decisión"
        pendientes = _escribir_cantidad_de_items(hechos["items_sin_decidir"])
        mensaje = f"{pendientes} sin decisión · {vencido}"
    return Aviso(tipo=Notificacion.ALERTA_PLAZO, titulo=titulo, mensaje=mensaje)


def _avisar_falla(evento: EventoDominio) -> Aviso:
    """HU07 CA1.1 y CA1.4: a la oficina, diciendo si detiene la operación."""
    hechos = evento.para_avisar
    mensaje = hechos["falla"]
    if hechos["detiene_operacion"]:
        mensaje = f"Detiene la operación · {mensaje}"
    return Aviso(
        tipo=Notificacion.ORDEN_MANTENIMIENTO,
        titulo=f"Falla reportada {evento.codigo_entidad} · {hechos['equipo_nombre']}",
        mensaje=mensaje,
    )


def _avisar_cambio_de_etapa(evento: EventoDominio) -> Aviso:
    """HU07 CA2.1: a los implicados. Si la unidad minera la resolvió sola, a la oficina."""
    hechos = evento.para_avisar
    destinatarios = hechos["implicados_ids"]
    if hechos["estado"] == "EN_OPERACION":
        destinatarios = None
    return Aviso(
        tipo=Notificacion.ORDEN_MANTENIMIENTO,
        titulo=f"{evento.codigo_entidad} · {hechos['estado_nombre']}",
        mensaje=f"{hechos['autor_nombre']} actualizó {hechos['equipo_nombre']}",
        destinatarios_ids=destinatarios,
    )


def _avisar_baja(evento: EventoDominio) -> Aviso:
    """HU07 CA6.1."""
    hechos = evento.para_avisar
    return Aviso(
        tipo=Notificacion.ORDEN_MANTENIMIENTO,
        titulo=f"Dado de baja: {hechos['equipo_nombre']} · {evento.codigo_entidad}",
        mensaje=f"{hechos['autor_nombre']}: {evento.motivo}",
        destinatarios_ids=hechos["implicados_ids"],
    )


def _escribir_carga(hechos: dict) -> str:
    """'4 ítems y 1 equipo'; sin nada, 'Viaje sin carga'."""
    partes = []
    if hechos["cantidad_de_items"]:
        partes.append(_escribir_cantidad_de_items(hechos["cantidad_de_items"]))
    equipos = hechos["cantidad_de_equipos"]
    if equipos:
        partes.append("1 equipo" if equipos == 1 else f"{equipos} equipos")
    return " y ".join(partes) or "Viaje sin carga"


def _avisar_despacho_registrado(evento: EventoDominio) -> Aviso:
    """HU05 CA2.1: a la sede que lo va a recibir."""
    hechos = evento.para_avisar
    return Aviso(
        tipo=Notificacion.DESPACHO,
        titulo=f"En camino {evento.codigo_entidad} · {hechos['placa']}",
        mensaje=f"{_escribir_carga(hechos)} · lo registró {hechos['autor_nombre']}",
        sede=hechos["sede_que_recibe"],
    )


def _avisar_despacho_anulado(evento: EventoDominio) -> Aviso:
    """HU05 CA5.1: a la sede que lo estaba esperando."""
    hechos = evento.para_avisar
    return Aviso(
        tipo=Notificacion.DESPACHO,
        titulo=f"Anulado el despacho {evento.codigo_entidad}",
        mensaje=f"{hechos['autor_nombre']}: {evento.motivo}",
        sede=hechos["sede_que_recibe"],
    )


def _avisar_recepcion(evento: EventoDominio) -> Aviso | None:
    """CU-06.1: a la sede que envió. Con faltantes avisa `FaltanteRegistrado`, no los dos."""
    hechos = evento.para_avisar
    if hechos["faltantes"]:
        return None
    return Aviso(
        tipo=Notificacion.DESPACHO,
        titulo=f"Llegó {evento.codigo_entidad} · {hechos['placa']}",
        mensaje=f"{hechos['autor_nombre']} confirmó la recepción",
        sede=hechos["sede_que_envia"],
    )


def _avisar_faltante(evento: EventoDominio) -> Aviso:
    """HU06 CA2.1: a la oficina, con lo que faltó."""
    hechos = evento.para_avisar
    return Aviso(
        tipo=Notificacion.FALTANTE,
        titulo=f"Faltante en {evento.codigo_entidad}",
        mensaje=", ".join(hechos["faltantes"]),
    )


def _avisar_reposicion(evento: EventoDominio) -> Aviso:
    """HU06 CA3.1: la oficina tiene un ítem más que decidir."""
    hechos = evento.para_avisar
    return Aviso(
        tipo=Notificacion.PEDIDO_NUEVO,
        titulo=f"Reposición en {evento.codigo_entidad} · {hechos['item_nombre']}",
        mensaje=f"{hechos['autor_nombre']}: {hechos['observacion']}",
    )


AVISOS: dict[str, Callable[[EventoDominio], Aviso | None]] = {
    "DespachoRegistrado": _avisar_despacho_registrado,
    "DespachoAnulado": _avisar_despacho_anulado,
    "RecepcionConfirmada": _avisar_recepcion,
    "FaltanteRegistrado": _avisar_faltante,
    "ReposicionSolicitada": _avisar_reposicion,
    "FallaReportada": _avisar_falla,
    "EtapaCambiada": _avisar_cambio_de_etapa,
    "EquipoDadoDeBaja": _avisar_baja,
    "PedidoRegistrado": _avisar_pedido_registrado,
    "ItemAgregado": _avisar_items_agregados,
    "DecisionTomada": _avisar_decision,
    "ResponsableAsignado": _avisar_cambio_de_responsables,
    "ConsultaRespondida": _avisar_respuesta,
    "ItemAnulado": _avisar_item_anulado,
    "PedidoAnulado": _avisar_pedido_anulado,
    "AlertaPedido": _avisar_alerta,
}


def armar_aviso(evento: EventoDominio) -> Aviso | None:
    """HU08 CA1.1. None si el evento no avisa a nadie (una lectura, una compra, un ingreso…)."""
    armar = AVISOS.get(evento.nombre)
    if armar is None:
        return None
    aviso = armar(evento)
    if aviso is None:
        return None
    return Aviso(
        tipo=aviso.tipo,
        titulo=_recortar(aviso.titulo, MAXIMO_DEL_TITULO),
        mensaje=_recortar(aviso.mensaje, MAXIMO_DEL_MENSAJE),
        destinatarios_ids=aviso.destinatarios_ids,
        sede=aviso.sede,
    )
