"""Datos que pide cada decisión y cada acción de atención, con los mensajes de sus criterios ·
HU04 CA1.5, CA3.2, CA4.3, CA5.5 y CA6.2. Se validan en el servicio aunque el formulario ya lo haya
hecho."""

from datetime import date
from decimal import Decimal

from django.utils import timezone

from apps.pedidos.services.validadores import validar_cantidad
from common.excepciones import ValidacionNegocio
from common.permisos import OFICINA
from common.validadores import limpiar_texto

MENSAJE_SIN_RESPONSABLE = "Asigne al menos un responsable."
MENSAJE_RESPONSABLE_NO_VALIDO = "Los responsables son usuarios activos de la oficina."
MENSAJE_SIN_SUSTITUTO = "Describa el artículo sustituto."
MENSAJE_FORMA_DEL_SUSTITUTO = "Indique si el sustituto se compra o sale de almacén."
MENSAJE_SIN_PREGUNTA = "Escriba la pregunta para la unidad minera."
MENSAJE_SIN_MOTIVO_NO_ENVIO = "Elija el motivo por el que no se envía."
MENSAJE_COMENTARIO_DEL_MOTIVO_OTRO = "Explique el motivo en un comentario."
MENSAJE_SIN_MOTIVO_POSTERGACION = "Escriba por qué se posterga."
MENSAJE_FECHA_PREVISTA = "La fecha prevista debe ser posterior a hoy."
MENSAJE_DOS_PARTES = "La atención parcial tiene dos partes."
MENSAJE_SUMA_DE_PARTES = "Las dos cantidades deben sumar {total}."
MENSAJE_FECHA_COMPRA_FUTURA = "La fecha de la compra no puede ser futura."

MOTIVO_QUE_EXIGE_COMENTARIO = "otro"  # nombre del catálogo del D03 §9.8


def exigir_texto(texto: str | None, mensaje: str, campo: str) -> str:
    """HU04 CA1.5: '  ¿De qué clase? ' → '¿De qué clase?'; vacío → ValidacionNegocio."""
    limpio = limpiar_texto(texto)
    if limpio is None:
        raise ValidacionNegocio(mensaje, campo=campo)
    return limpio


def validar_responsables(usuarios: list | None, campo: str = "responsables") -> list:
    """HU04 CA1.1, CA1.2 y CA2.4: al menos uno, todos de la oficina y activos, sin repetir."""
    if not usuarios:
        raise ValidacionNegocio(MENSAJE_SIN_RESPONSABLE, campo=campo)
    for usuario in usuarios:
        if not usuario.is_active or not usuario.tiene_rol(OFICINA):
            raise ValidacionNegocio(MENSAJE_RESPONSABLE_NO_VALIDO, campo=campo)
    return list(dict.fromkeys(usuarios))


def validar_fecha_prevista(fecha: date | None, momento, campo: str) -> date:
    """HU04 CA6.2: posterior al día de hoy en Lima (CG7)."""
    if fecha is None or fecha <= timezone.localdate(momento):
        raise ValidacionNegocio(MENSAJE_FECHA_PREVISTA, campo=campo)
    return fecha


def validar_partes(partes: list | None, total: Decimal) -> list[Decimal]:
    """HU04 CA4.3: dos partes mayores que cero que suman la cantidad. 6 y 4 para 10 → [6, 4]."""
    if not partes or len(partes) != 2:
        raise ValidacionNegocio(MENSAJE_DOS_PARTES, campo="partes")
    primera = validar_cantidad(partes[0].get("cantidad"), "partes.0.cantidad")
    segunda = validar_cantidad(partes[1].get("cantidad"), "partes.1.cantidad")
    if primera + segunda != total:
        mensaje = MENSAJE_SUMA_DE_PARTES.format(total=f"{total.normalize():f}")
        raise ValidacionNegocio(mensaje, campo="partes")
    return [primera, segunda]


def validar_fecha_de_compra(fecha, ahora):
    """HU04 CA3.1 y CA3.2: sin fecha se usa la del momento; una futura se rechaza."""
    if fecha is None:
        return ahora
    if fecha > ahora:
        raise ValidacionNegocio(MENSAJE_FECHA_COMPRA_FUTURA, campo="fecha_hora_compra")
    return fecha
