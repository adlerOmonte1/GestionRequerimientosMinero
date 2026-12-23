"""Decidir la atención de un ítem · HU04 · CU-04.1, CU-04.4, CU-04.5 y CU-04.6 · RF16, RF19 a RF21.

Secuencia: docs/modulos/M03-atencion-oficina/diagramas/secuencia/CU-04.1-*

Strategy (D08 §5.2): cada decisión tiene su función para validar sus datos y otra para aplicarla.
Agregar una decisión nueva es sumar una fila a `ESTRATEGIAS`, sin tocar las demás. La atención
parcial divide el ítem y aplica una de ellas a cada parte.
"""

from collections.abc import Callable
from dataclasses import dataclass

from django.db import transaction

from apps.pedidos.models import ConsultaItem, PedidoItem
from apps.pedidos.repositories import ItemRepositorio
from apps.pedidos.services.divisor import dividir_item
from apps.pedidos.services.estados import decisiones_posibles
from apps.pedidos.services.eventos import evento_de_item, listar_ids_de_responsables
from common.eventos import Accion, PublicadorEventos, publicador_global
from common.excepciones import TransicionNoPermitida, ValidacionNegocio
from common.reloj import Reloj, reloj_del_sistema
from common.validadores import limpiar_texto

from .cambios import aplicar_transicion, bloquear_item, guardar_item, limpiar_datos_de_la_decision
from .responsables import dejar_como_responsables, escribir_nombres, retirar_responsables
from .validadores import (
    MENSAJE_COMENTARIO_DEL_MOTIVO_OTRO,
    MENSAJE_DOS_PARTES,
    MENSAJE_FORMA_DEL_SUSTITUTO,
    MENSAJE_SIN_MOTIVO_NO_ENVIO,
    MENSAJE_SIN_MOTIVO_POSTERGACION,
    MENSAJE_SIN_PREGUNTA,
    MENSAJE_SIN_SUSTITUTO,
    MOTIVO_QUE_EXIGE_COMENTARIO,
    exigir_texto,
    validar_fecha_prevista,
    validar_partes,
    validar_responsables,
)

MENSAJE_DECISION_NO_ADMITIDA = "El ítem ya no admite esa decisión: recargue el pedido."


@dataclass(frozen=True)
class Estrategia:
    """`validar(decision, momento, prefijo)` devuelve los datos limpios; `aplicar(item, limpios,
    autor, momento)` cambia el ítem."""

    validar: Callable
    aplicar: Callable


# --- Comprar y Stock de almacén (CA1.1 y CA1.2) ---------------------------------------------------


def _validar_con_responsables(decision: dict, momento, prefijo: str) -> dict:
    responsables = validar_responsables(decision.get("responsables"), prefijo + "responsables")
    return {"responsables": responsables}


def _aplicar_comprar(item, limpios: dict, autor, momento) -> None:
    comentario = f"Compra: {escribir_nombres(limpios['responsables'])}"
    aplicar_transicion(item, "comprar", autor, comentario)
    dejar_como_responsables(item, limpios["responsables"], autor, momento)


def _aplicar_stock(item, limpios: dict, autor, momento) -> None:
    comentario = f"Separa: {escribir_nombres(limpios['responsables'])}"
    aplicar_transicion(item, "stock", autor, comentario)
    dejar_como_responsables(item, limpios["responsables"], autor, momento)


# --- Reemplazo (CA1.3, RN07) ----------------------------------------------------------------------


def _validar_reemplazo(decision: dict, momento, prefijo: str) -> dict:
    sustituto = exigir_texto(
        decision.get("sustituto"), MENSAJE_SIN_SUSTITUTO, prefijo + "sustituto"
    )
    forma = decision.get("forma")
    if forma not in ("COMPRAR", "STOCK"):
        raise ValidacionNegocio(MENSAJE_FORMA_DEL_SUSTITUTO, campo=prefijo + "forma")
    limpios = _validar_con_responsables(decision, momento, prefijo)
    return {**limpios, "sustituto": sustituto, "forma": forma}


def _aplicar_reemplazo(item, limpios: dict, autor, momento) -> None:
    item.descripcion_reemplazo = limpios["sustituto"]
    aplicar = _aplicar_comprar if limpios["forma"] == "COMPRAR" else _aplicar_stock
    aplicar(item, limpios, autor, momento)


# --- Consultar (CA1.4) ----------------------------------------------------------------------------


def _validar_consulta(decision: dict, momento, prefijo: str) -> dict:
    pregunta = exigir_texto(decision.get("pregunta"), MENSAJE_SIN_PREGUNTA, prefijo + "pregunta")
    return {"pregunta": pregunta}


def _aplicar_consulta(item, limpios: dict, autor, momento) -> None:
    aplicar_transicion(item, "consultar", autor, limpios["pregunta"])
    ConsultaItem.objects.create(
        pedido_item=item,
        pregunta=limpios["pregunta"],
        usuario_pregunta=autor,
        fecha_pregunta=momento,
    )


# --- Postergar (CA6.1 y CA6.2, RN10) --------------------------------------------------------------


def _validar_postergacion(decision: dict, momento, prefijo: str) -> dict:
    motivo = exigir_texto(
        decision.get("motivo_postergacion"),
        MENSAJE_SIN_MOTIVO_POSTERGACION,
        prefijo + "motivo_postergacion",
    )
    fecha = validar_fecha_prevista(
        decision.get("fecha_prevista"), momento, prefijo + "fecha_prevista"
    )
    return {"motivo_postergacion": motivo, "fecha_prevista": fecha}


def _aplicar_postergacion(item, limpios: dict, autor, momento) -> None:
    item.motivo_postergacion = limpios["motivo_postergacion"]
    item.fecha_prevista = limpios["fecha_prevista"]
    comentario = f"Hasta el {limpios['fecha_prevista']:%d/%m}: {limpios['motivo_postergacion']}"
    aplicar_transicion(item, "postergar", autor, comentario)
    retirar_responsables(item, autor, momento)


# --- No enviar (CA5.1, RN08 y RN09) ---------------------------------------------------------------


def _validar_no_envio(decision: dict, momento, prefijo: str) -> dict:
    motivo = decision.get("motivo_no_envio")
    if motivo is None:
        raise ValidacionNegocio(MENSAJE_SIN_MOTIVO_NO_ENVIO, campo=prefijo + "motivo_no_envio")
    comentario = limpiar_texto(decision.get("comentario"))
    if motivo.nombre.strip().casefold() == MOTIVO_QUE_EXIGE_COMENTARIO and comentario is None:
        raise ValidacionNegocio(MENSAJE_COMENTARIO_DEL_MOTIVO_OTRO, campo=prefijo + "comentario")
    return {"motivo_no_envio": motivo, "comentario": comentario}


def _aplicar_no_envio(item, limpios: dict, autor, momento) -> None:
    item.motivo_no_envio = limpios["motivo_no_envio"]
    item.comentario_no_envio = limpios["comentario"]
    detalle = [limpios["motivo_no_envio"].nombre, limpios["comentario"]]
    aplicar_transicion(item, "no_enviar", autor, ": ".join(filter(None, detalle)))
    retirar_responsables(item, autor, momento)


ESTRATEGIAS = {
    "COMPRAR": Estrategia(_validar_con_responsables, _aplicar_comprar),
    "STOCK": Estrategia(_validar_con_responsables, _aplicar_stock),
    "REEMPLAZO": Estrategia(_validar_reemplazo, _aplicar_reemplazo),
    "CONSULTAR": Estrategia(_validar_consulta, _aplicar_consulta),
    "POSTERGAR": Estrategia(_validar_postergacion, _aplicar_postergacion),
    "NO_ENVIAR": Estrategia(_validar_no_envio, _aplicar_no_envio),
}


def _exigir_que_el_estado_la_admita(item, opcion: str) -> None:
    """CA1.9. Un FALTANTE «se decide de nuevo»: primero vuelve a REGISTRADO."""
    if opcion not in decisiones_posibles(item.estado):
        raise TransicionNoPermitida(MENSAJE_DECISION_NO_ADMITIDA)


def _valores_de_la_decision(item) -> dict:
    """HU09 CA4.2. {'estado': 'POR_COMPRAR', 'cantidad': '4.000', 'responsables': 'Luis Huamán'}."""
    vigentes = item.asignaciones.filter(fecha_retiro__isnull=True)
    return {
        "nombre": item.descripcion,
        "estado": item.estado,
        "cantidad": str(item.cantidad),
        "responsables": escribir_nombres(fila.usuario_asignado for fila in vigentes) or None,
        "sustituto": item.descripcion_reemplazo,
        "fecha_prevista": item.fecha_prevista.isoformat() if item.fecha_prevista else None,
    }


def _aplicar_una_decision(item, opcion: str, limpios: dict, autor, momento) -> None:
    if item.estado == PedidoItem.FALTANTE:
        aplicar_transicion(item, "decidir_de_nuevo", autor)
    if item.estado == PedidoItem.REGISTRADO:
        limpiar_datos_de_la_decision(item)
    ESTRATEGIAS[opcion].aplicar(item, limpios, autor, momento)
    guardar_item(item, autor, momento)


def _hechos_de_la_decision(item) -> dict:
    """HU08 CA1.2: a quién se avisa y qué se le dice, según cómo quedó el ítem."""
    consulta = None
    if item.estado == PedidoItem.EN_CONSULTA:
        consulta = ItemRepositorio.consulta_abierta(item)
    return {
        "estado": item.estado,
        "responsables_ids": listar_ids_de_responsables(item),
        "pregunta": consulta.pregunta if consulta else None,
        "motivo_no_envio": item.motivo_no_envio.nombre if item.motivo_no_envio else None,
        "motivo_postergacion": item.motivo_postergacion,
        "fecha_prevista": item.fecha_prevista,
    }


def _publicar_decision(item, autor, publicador, estado_anterior: str) -> None:
    motivo = item.motivo_no_envio.nombre if item.motivo_no_envio else None
    publicador.publicar(
        evento_de_item(
            "DecisionTomada",
            Accion.CAMBIAR_ESTADO,
            item,
            autor,
            hechos=_hechos_de_la_decision(item),
            motivo=motivo,
            valores_anteriores={"nombre": item.descripcion, "estado": estado_anterior},
            valores_nuevos=_valores_de_la_decision(item),
        )
    )


def _validar_las_partes(partes: list | None, item, momento) -> list[tuple]:
    """CA4.1 y CA4.3: cada parte con su cantidad, su decisión y los datos de esa decisión."""
    cantidades = validar_partes(partes, item.cantidad)
    limpias = []
    for posicion, parte in enumerate(partes):
        opcion = parte.get("opcion")
        if opcion not in ESTRATEGIAS:
            raise ValidacionNegocio(MENSAJE_DOS_PARTES, campo=f"partes.{posicion}.opcion")
        limpios_de_la_parte = ESTRATEGIAS[opcion].validar(parte, momento, f"partes.{posicion}.")
        limpias.append((cantidades[posicion], opcion, limpios_de_la_parte))
    return limpias


def _atender_en_parte(item, partes: list | None, autor, momento, publicador) -> None:
    """CA4.1: la línea se queda con la primera parte y nace otra, ligada a ella, con el saldo."""
    primera, segunda = _validar_las_partes(partes, item, momento)
    estado_anterior = item.estado
    saldo = dividir_item(item, primera[0], PedidoItem.DIVISION_PARCIAL, autor)
    publicador.publicar(
        evento_de_item(
            "ItemDividido",
            Accion.MODIFICAR,
            item,
            autor,
            valores_anteriores={"cantidad": str(item.cantidad + saldo.cantidad)},
            valores_nuevos={"cantidad": str(item.cantidad), "saldo": str(saldo.cantidad)},
        )
    )
    _aplicar_una_decision(item, primera[1], primera[2], autor, momento)
    _publicar_decision(item, autor, publicador, estado_anterior)
    _aplicar_una_decision(saldo, segunda[1], segunda[2], autor, momento)
    _publicar_decision(saldo, autor, publicador, PedidoItem.REGISTRADO)


def decidir_atencion(
    item: PedidoItem,
    decision: dict,
    autor,
    *,
    version: int,
    publicador: PublicadorEventos = publicador_global,
    reloj: Reloj = reloj_del_sistema,
) -> PedidoItem:
    """CU-04.1 CA1.1 a CA1.9. `decision["opcion"]` es una de las siete decisiones."""
    opcion = decision["opcion"]
    momento = reloj.ahora()
    with transaction.atomic():
        item = bloquear_item(item, version)
        _exigir_que_el_estado_la_admita(item, opcion)
        if opcion == "PARCIAL":
            _atender_en_parte(item, decision.get("partes"), autor, momento, publicador)
        else:
            limpios = ESTRATEGIAS[opcion].validar(decision, momento, "")
            estado_anterior = item.estado
            _aplicar_una_decision(item, opcion, limpios, autor, momento)
            _publicar_decision(item, autor, publicador, estado_anterior)
    return item
