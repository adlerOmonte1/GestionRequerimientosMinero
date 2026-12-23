"""Lo que se comprueba de un despacho y de cada línea recibida · HU05 CA2.6 y CA2.7 · HU06 CA1.1 a
CA1.5. Son reglas, no formato: el formato lo revisan los serializers."""

from decimal import Decimal

from common.excepciones import SinPermiso, ValidacionNegocio
from common.permisos import UNIDAD_MINERA
from common.validadores import limpiar_texto

MENSAJE_SOLO_HACIA_LA_OFICINA = "La unidad minera solo registra despachos hacia la oficina."
MENSAJE_ITEMS_HACIA_LA_OFICINA = "Los ítems del almacén solo viajan hacia la unidad minera."
MENSAJE_SIN_CARGA = "Indique el motivo del viaje sin carga."
MENSAJE_ITEM_REPETIDO = "Cada ítem va una sola vez en el despacho."
MENSAJE_SIN_MOTIVO_DE_ANULACION = "Escriba el motivo de la anulación."
MENSAJE_EQUIPO = "Un equipo solo se confirma como llegado."
MENSAJE_MAS_DE_LO_ENVIADO = (
    "Se enviaron {enviada}: no se puede recibir más. Si llegó de más o algo distinto, márquelo "
    "como diferente y anótelo en el comentario."
)
MENSAJE_FALTANTE_COMPLETO = "Si hay un faltante, indique cuánto llegó."
MENSAJE_NADA_OBSERVADO = "Si no llegó nada, márquelo como faltante."
MENSAJE_SIN_COMENTARIO = "Escriba qué pasó con lo que llegó dañado o diferente."


def exigir_sentido_permitido(sentido: str, autor) -> None:
    """HU05 CA2.6: la mina solo envía hacia la oficina."""
    if sentido == "HACIA_MINA" and autor.tiene_rol(UNIDAD_MINERA):
        raise SinPermiso(MENSAJE_SOLO_HACIA_LA_OFICINA, campo="sentido")


def validar_carga(sentido: str, items: list, equipos: list, motivo: str | None) -> str | None:
    """HU05 CA2.7. Devuelve el motivo si el viaje no lleva nada; con carga, None."""
    if items and sentido != "HACIA_MINA":
        raise ValidacionNegocio(MENSAJE_ITEMS_HACIA_LA_OFICINA, campo="items")
    ids = [fila["pedido_item_id"] for fila in items]
    if len(ids) != len(set(ids)):
        raise ValidacionNegocio(MENSAJE_ITEM_REPETIDO, campo="items")
    if items or equipos:
        return None
    motivo = limpiar_texto(motivo)
    if motivo is None:
        raise ValidacionNegocio(MENSAJE_SIN_CARGA, campo="motivo_sin_carga")
    return motivo


def exigir_motivo_de_anulacion_del_despacho(motivo: str | None) -> str:
    """HU05 CA5.1."""
    motivo = limpiar_texto(motivo)
    if motivo is None:
        raise ValidacionNegocio(MENSAJE_SIN_MOTIVO_DE_ANULACION, campo="motivo")
    return motivo


def validar_linea_recibida(detalle, linea: dict) -> dict:
    """HU06 CA1.1 a CA1.5. De 10 enviados, {'cantidad_recibida': 7, 'estado_recepcion':
    'CONFORME'} → {'cantidad': 7, 'estado': 'FALTANTE', 'comentario': None}."""
    cantidad = linea["cantidad_recibida"]
    estado = linea["estado_recepcion"]
    comentario = limpiar_texto(linea.get("comentario"))
    if detalle.orden_mantenimiento_id is not None:
        if estado != "CONFORME" or cantidad != Decimal("1"):
            raise ValidacionNegocio(MENSAJE_EQUIPO, campo="lineas")
    else:
        _exigir_cantidad_coherente(detalle.cantidad_enviada, cantidad, estado)
    if estado in ("DANADO", "DIFERENTE"):
        if comentario is None:
            raise ValidacionNegocio(MENSAJE_SIN_COMENTARIO, campo="lineas")
    elif cantidad < detalle.cantidad_enviada:
        estado = "FALTANTE"  # RN24: lo que no llegó es un faltante, se haya marcado o no
    return {"cantidad": cantidad, "estado": estado, "comentario": comentario}


def _exigir_cantidad_coherente(enviada: Decimal, recibida: Decimal, estado: str) -> None:
    if recibida > enviada:
        texto = f"{enviada.normalize():f}"
        raise ValidacionNegocio(MENSAJE_MAS_DE_LO_ENVIADO.format(enviada=texto), campo="lineas")
    if estado == "FALTANTE" and recibida == enviada:
        raise ValidacionNegocio(MENSAJE_FALTANTE_COMPLETO, campo="lineas")
    if estado in ("DANADO", "DIFERENTE") and recibida == 0:
        raise ValidacionNegocio(MENSAJE_NADA_OBSERVADO, campo="lineas")
