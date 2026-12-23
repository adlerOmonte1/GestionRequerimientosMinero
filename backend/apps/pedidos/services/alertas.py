"""Alertar por pedidos sin leer o sin decisión · HU08 · CU-08.3 · RF43.

Secuencia: docs/modulos/M07-notificaciones-alertas/diagramas/secuencia/CU-08.3-*

Vive en `pedidos`, que conoce los pedidos y los plazos; publica `AlertaPedido` y `notificaciones`
arma el aviso, sin repetirlo (CA3.5). Lo corre cron cada 5 minutos (`alertas_por_plazo`).
"""

from datetime import datetime, timedelta

from django.db import transaction

from apps.catalogos.repositories import ParametroRepositorio
from apps.pedidos.models import Pedido
from apps.pedidos.repositories import PedidoRepositorio
from common.eventos import Accion, EventoDominio, PublicadorEventos, publicador_global
from common.reloj import Reloj, reloj_del_sistema

CLAVE_DEL_PLAZO_URGENTE = "plazo_alerta_urgente_min"
CLAVE_DEL_PLAZO_REGULAR = "plazo_alerta_regular_min"

# Las dos condiciones de CU-08.3; cada pedido se alerta una vez por cada una (CA3.5).
SIN_LEER = "SIN_LEER"
SIN_DECISION = "SIN_DECISION"


def _leer_plazo_en_minutos(clave: str) -> int:
    """'30' → 30. Se lee cada vez: el Administrador lo cambia en la W31 (CU-01.6 CA6.1)."""
    return int(ParametroRepositorio.obtener_por_clave(clave).valor)


def leer_plazos_de_atencion() -> dict:
    """CU-08.3 CA3.3. Los minutos vigentes por tipo: {urgente (True): 30, los demás (False): 180}.
    Los usan las alertas y el indicador I3."""
    return {
        True: _leer_plazo_en_minutos(CLAVE_DEL_PLAZO_URGENTE),
        False: _leer_plazo_en_minutos(CLAVE_DEL_PLAZO_REGULAR),
    }


def _evento_de_alerta(pedido: Pedido, condicion: str, plazos: dict, pendientes: int = 0):
    es_urgente = pedido.tipo == Pedido.URGENTE
    return EventoDominio(
        nombre="AlertaPedido",
        accion=Accion.MODIFICAR,
        entidad="pedido",
        entidad_id=pedido.pk,
        codigo_entidad=pedido.codigo,
        se_audita=False,  # no cambia ningún registro
        para_avisar={
            "pedido_id": pedido.pk,
            "urgente": es_urgente,
            "condicion": condicion,
            "items_sin_decidir": pendientes,
            "plazo_en_minutos": plazos[es_urgente],
        },
    )


def _calcular_limites(momento: datetime, plazos: dict) -> dict:
    """Lo registrado antes de estas horas ya venció. A las 10:00, con 30 y 180 minutos:
    {urgente: 09:30, regular: 07:00}."""
    return {
        es_urgente: momento - timedelta(minutes=minutos) for es_urgente, minutos in plazos.items()
    }


def alertar_pedidos_atrasados(
    *,
    publicador: PublicadorEventos = publicador_global,
    reloj: Reloj = reloj_del_sistema,
) -> int:
    """HU08 CA3.1 a CA3.4. Devuelve cuántos pedidos están fuera de plazo."""
    plazos = leer_plazos_de_atencion()
    limites = _calcular_limites(reloj.ahora(), plazos)

    with transaction.atomic():
        sin_leer = PedidoRepositorio.sin_leer_fuera_de_plazo(limites)
        for pedido in sin_leer:
            publicador.publicar(_evento_de_alerta(pedido, SIN_LEER, plazos))
        sin_decision = PedidoRepositorio.leidos_con_items_fuera_de_plazo(limites)
        for pedido in sin_decision:
            publicador.publicar(
                _evento_de_alerta(pedido, SIN_DECISION, plazos, pedido.items_sin_decidir)
            )
    return len(sin_leer) + len(sin_decision)
