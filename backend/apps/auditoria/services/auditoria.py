"""Auditar cada operación · HU09 · CU-09.1 · RF44, RNF12.

Secuencia: docs/modulos/M08-auditoria-historial/diagramas/secuencia/CU-09.1-*.md

Es el único punto que escribe en `evento_auditoria`. No lo llama ningún servicio: la app lo
suscribe al publicador de eventos (`apps.py`) y se ejecuta dentro de la transacción de la
operación que audita. Si la operación se revierte, su auditoría también (CA1.3).
"""

from apps.auditoria.models import EventoAuditoria
from common.eventos import EventoDominio

# Un intento de ingreso con un usuario que no existe no tiene registro al que referirse (P-03).
SIN_REGISTRO = 0

# Los servicios no publican contraseñas; esto es una segunda barrera (RNF22).
CLAVES_QUE_NUNCA_SE_GUARDAN = {
    "password",
    "clave",
    "clave_actual",
    "clave_nueva",
    "clave_temporal",
    "contrasena",
}


def _quitar_contrasenas(campos_auditados: dict | None) -> dict | None:
    """{'clave': 'x', 'cargo': 'Jefe'} → {'cargo': 'Jefe'}."""
    if campos_auditados is None:
        return None
    sin_contrasenas = {}
    for campo, contenido in campos_auditados.items():
        if campo not in CLAVES_QUE_NUNCA_SE_GUARDAN:
            sin_contrasenas[campo] = contenido
    return sin_contrasenas


def guardar_evento(evento: EventoDominio) -> EventoAuditoria | None:
    """CU-09.1 CA1.1 y CA1.4. Una fila por evento, con usuario, fecha y hora (las pone la base),
    operación, registro afectado y valores anterior y posterior. Un evento que no cambia ningún
    registro, como una alerta por plazo, no se guarda (RF44)."""
    if not evento.se_audita:
        return None
    return EventoAuditoria.objects.create(
        usuario_id=evento.usuario_id,
        accion=evento.accion,
        entidad=evento.entidad,
        entidad_id=evento.entidad_id or SIN_REGISTRO,
        codigo_entidad=evento.codigo_entidad,
        valores_anteriores=_quitar_contrasenas(evento.valores_anteriores),
        valores_nuevos=_quitar_contrasenas(evento.valores_nuevos),
        motivo=evento.motivo,
        direccion_ip=evento.direccion_ip,
    )
