"""Pruebas de CU-09.1 · Auditar cada operación: el suscriptor que guarda los eventos.

La auditoría solo depende de `common`: estas pruebas publican eventos como lo hacen los servicios
de las otras apps, sin importarlas.
"""

import pytest
from django.db import DatabaseError, transaction

from apps.auditoria.models import EventoAuditoria
from apps.auditoria.services.auditoria import guardar_evento
from common.eventos import Accion, EventoDominio, PublicadorEventos

pytestmark = pytest.mark.django_db


def crear_publicador_con_auditoria() -> PublicadorEventos:
    publicador = PublicadorEventos()
    publicador.suscribir(guardar_evento)
    return publicador


def escribir_evento(**cambios) -> EventoDominio:
    campos_del_evento = {
        "nombre": "CatalogoModificado",
        "accion": Accion.MODIFICAR,
        "entidad": "frente_area",
        "entidad_id": 7,
        "valores_anteriores": {"nombre": "Frente 1"},
        "valores_nuevos": {"nombre": "Frente Norte"},
    }
    campos_del_evento.update(cambios)
    return EventoDominio(**campos_del_evento)


def test_hu09_ca1_1_guarda_usuario_fecha_accion_registro_y_valores(administrador):
    """HU09 CA1.1 · Dada una operación que cambia datos, cuando se realiza, entonces queda un
    registro con usuario, fecha y hora, operación, registro afectado y valores."""
    publicador = crear_publicador_con_auditoria()

    publicador.publicar(escribir_evento(usuario_id=administrador.pk, direccion_ip="190.12.34.56"))

    (fila,) = EventoAuditoria.objects.all()
    assert (fila.usuario, fila.accion, fila.entidad, fila.entidad_id) == (
        administrador,
        "MODIFICAR",
        "frente_area",
        7,
    )
    assert fila.valores_anteriores == {"nombre": "Frente 1"}
    assert fila.valores_nuevos == {"nombre": "Frente Norte"}
    assert fila.fecha_hora is not None
    assert fila.direccion_ip == "190.12.34.56"


def test_hu09_ca1_1_nunca_guarda_contrasenas(administrador):
    """HU09 CA1.1 · Dado un evento que trajera una contraseña, cuando se guarda, entonces la
    contraseña no queda en la auditoría."""
    publicador = crear_publicador_con_auditoria()

    publicador.publicar(
        escribir_evento(
            valores_nuevos={"clave": "secreta", "clave_temporal": "x", "debe_cambiar_clave": True}
        )
    )

    (fila,) = EventoAuditoria.objects.all()
    assert fila.valores_nuevos == {"debe_cambiar_clave": True}


def test_hu09_ca1_1_un_evento_sin_registro_se_guarda_con_identificador_cero():
    """HU09 CA1.1 · Dado un intento de ingreso con un usuario que no existe, cuando se audita,
    entonces queda con el identificador 0 (P-03)."""
    publicador = crear_publicador_con_auditoria()

    publicador.publicar(
        escribir_evento(accion=Accion.SESION_FALLIDA, entidad="usuario", entidad_id=None)
    )

    (fila,) = EventoAuditoria.objects.all()
    assert (fila.entidad_id, fila.usuario) == (0, None)


def test_hu09_ca1_3_una_operacion_que_se_revierte_no_deja_auditoria():
    """HU09 CA1.3 · Dada una operación que falla y se revierte, cuando se consulta la auditoría,
    entonces no figura un cambio que no ocurrió."""

    def fallar(evento):
        raise RuntimeError("falla después de auditar")

    publicador = crear_publicador_con_auditoria()
    publicador.suscribir(fallar)

    with pytest.raises(RuntimeError), transaction.atomic():
        publicador.publicar(escribir_evento())

    assert EventoAuditoria.objects.count() == 0


@pytest.mark.parametrize("operacion", ["modificar", "eliminar"])
def test_hu09_ca1_2_la_base_rechaza_modificar_o_eliminar_un_registro(operacion):
    """HU09 CA1.2 · Dado un registro de auditoría, cuando cualquiera intenta modificarlo o
    eliminarlo, entonces el sistema no lo permite (RNF12)."""
    crear_publicador_con_auditoria().publicar(escribir_evento())

    with pytest.raises(DatabaseError), transaction.atomic():
        if operacion == "modificar":
            EventoAuditoria.objects.update(motivo="alterado")
        else:
            EventoAuditoria.objects.all().delete()

    assert EventoAuditoria.objects.get().motivo is None


def test_hu09_ca1_1_la_auditoria_queda_suscrita_al_publicador_de_los_servicios():
    """HU09 CA1.1 · Dado el sistema en marcha, cuando un servicio publica con el publicador
    global, entonces la auditoría lo guarda sin que el servicio la conozca."""
    from common.eventos import publicador_global

    publicador_global.publicar(escribir_evento())

    assert EventoAuditoria.objects.count() == 1


def test_hu09_ca1_1_un_evento_que_no_cambia_registros_no_se_guarda():
    """CA1.1. Se audita lo que crea o cambia un registro; una alerta por plazo no lo hace."""
    alerta = EventoDominio(
        nombre="AlertaPedido",
        accion=Accion.MODIFICAR,
        entidad="pedido",
        entidad_id=1,
        se_audita=False,
    )

    assert guardar_evento(alerta) is None
    assert EventoAuditoria.objects.count() == 0
