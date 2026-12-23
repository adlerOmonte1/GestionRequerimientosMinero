"""Datos que pide cada operación de mantenimiento, con los mensajes de sus criterios · HU07.
Se validan en el servicio aunque el formulario ya lo haya hecho."""

from datetime import date

from django.utils import timezone

from apps.catalogos.services.parametros import leer_parametro
from common.excepciones import SinPermiso, ValidacionNegocio
from common.fotos import validar_archivo_de_foto
from common.validadores import limpiar_texto

from .estados import (
    EVENTOS_CON_COMENTARIO,
    EVENTOS_CON_RESPONSABLE,
    EVENTOS_DE_CAMBIO_DE_ETAPA,
    PERFIL_DEL_EVENTO,
)

MENSAJE_SIN_FALLA = "Describa la falla."
MENSAJE_SIN_FECHA = "Indique cuándo falló el equipo."
MENSAJE_FECHA_FUTURA = "La fecha de la falla no puede ser futura."
MENSAJE_SIN_DETIENE = "Indique si la falla detiene la operación."
MENSAJE_EQUIPO_DE_BAJA = "El equipo está dado de baja: no admite un nuevo reporte."
MENSAJE_ORDEN_ABIERTA = "El equipo ya tiene una orden abierta: {codigo} ({estado})."
MENSAJE_SIN_TIPO = "Elija el tipo de equipo."
MENSAJE_CODIGO_REPETIDO = "Ya hay un equipo con ese código."
MENSAJE_SERIE_REPETIDA = "Ya hay un equipo con ese número de serie."
MENSAJE_EVENTO = "Elija qué pasó con el equipo."
MENSAJE_PERFIL = "Su perfil no puede registrar este cambio."
MENSAJE_SIN_COMENTARIO = "Escriba un comentario que explique el cambio."
MENSAJE_SIN_RESPONSABLE = "Indique quién lo lleva o lo recoge."
MENSAJE_DOS_RESPONSABLES = "Elija un usuario o escriba el nombre de un tercero, no los dos."
MENSAJE_SIN_TALLER = "Elija el taller."
MENSAJE_TALLER_INACTIVO = "Ese taller está desactivado: elija otro."
MENSAJE_SIN_MOTIVO = "Escriba el motivo de la baja."


def validar_reporte(datos: dict, ahora) -> dict:
    """HU07 CA1.1, CA1.4 y CA1.5: los datos del reporte, ya limpios."""
    falla = limpiar_texto(datos.get("falla_observada"))
    if falla is None:
        raise ValidacionNegocio(MENSAJE_SIN_FALLA, campo="falla_observada")
    if datos.get("detiene_operacion") is None:
        raise ValidacionNegocio(MENSAJE_SIN_DETIENE, campo="detiene_operacion")
    foto = datos.get("foto")
    if foto is not None:
        validar_archivo_de_foto(foto, "foto", leer_parametro("foto_tamano_max_kb"))
    return {
        "falla_observada": falla,
        "posible_causa": limpiar_texto(datos.get("posible_causa")),
        "fecha_falla": _validar_fecha_de_la_falla(datos.get("fecha_falla"), ahora),
        "detiene_operacion": datos["detiene_operacion"],
        "foto": foto,
    }


def _validar_fecha_de_la_falla(fecha: date | None, ahora) -> date:
    """CA1.5: hoy en Lima es el último día admitido."""
    if fecha is None:
        raise ValidacionNegocio(MENSAJE_SIN_FECHA, campo="fecha_falla")
    if fecha > timezone.localtime(ahora).date():
        raise ValidacionNegocio(MENSAJE_FECHA_FUTURA, campo="fecha_falla")
    return fecha


def exigir_evento_de_etapa(evento: str | None, autor) -> None:
    """HU07 CA2.1 · RNF11: el evento existe y es del perfil de quien lo registra."""
    if evento not in EVENTOS_DE_CAMBIO_DE_ETAPA:
        raise ValidacionNegocio(MENSAJE_EVENTO, campo="evento")
    if not autor.tiene_rol(PERFIL_DEL_EVENTO[evento]):
        raise SinPermiso(MENSAJE_PERFIL)


def validar_comentario(evento: str, texto: str | None) -> str | None:
    """HU07 CA2.3 y CA2.4: algunos cambios se explican."""
    comentario = limpiar_texto(texto)
    if comentario is None and evento in EVENTOS_CON_COMENTARIO:
        raise ValidacionNegocio(MENSAJE_SIN_COMENTARIO, campo="comentario")
    return comentario


def validar_responsable(evento: str, datos: dict) -> tuple:
    """HU07 CA3.1 a CA3.3: (usuario, None) o (None, 'Juan Pérez'); nunca los dos."""
    usuario = datos.get("responsable")
    tercero = limpiar_texto(datos.get("responsable_tercero"))
    if usuario is not None and tercero is not None:
        raise ValidacionNegocio(MENSAJE_DOS_RESPONSABLES, campo="responsable")
    exigido = evento in EVENTOS_CON_RESPONSABLE or evento == "dar_de_baja"
    if exigido and usuario is None and tercero is None:
        raise ValidacionNegocio(MENSAJE_SIN_RESPONSABLE, campo="responsable")
    return usuario, tercero


def validar_taller(evento: str, taller):
    """HU07 CA5.2: para dejarlo en el taller hay que decir en cuál."""
    if evento != "entregar_al_taller":
        return None
    if taller is None:
        raise ValidacionNegocio(MENSAJE_SIN_TALLER, campo="taller_externo")
    if not taller.activo:
        raise ValidacionNegocio(MENSAJE_TALLER_INACTIVO, campo="taller_externo")
    return taller


def validar_motivo_de_baja(texto: str | None) -> str:
    """HU07 CA6.2."""
    motivo = limpiar_texto(texto)
    if motivo is None:
        raise ValidacionNegocio(MENSAJE_SIN_MOTIVO, campo="motivo")
    return motivo
