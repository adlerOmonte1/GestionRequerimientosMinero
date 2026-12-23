"""Los siete indicadores del D02 §12 · HU10 · CU-10.2 · RF52.

Secuencia: docs/modulos/M09-reportes/diagramas/secuencia/CU-10.2-*

«Enviados» y «mantenimiento» se toman por la fecha de envío y de reporte; «despachos» por la fecha
de salida, sin los anulados."""

from datetime import timedelta

from apps.despachos.models import Despacho, DespachoDetalle
from apps.mantenimiento.models import OrdenMantenimiento
from apps.mantenimiento.services.tiempos import ETAPA_POR_ESTADO, medir_tiempos_de_la_orden
from apps.pedidos.models import Pedido
from apps.pedidos.services.alertas import leer_plazos_de_atencion
from apps.reportes.repositories import ReporteRepositorio
from common.reloj import Reloj, reloj_del_sistema

from .formulas import calcular_porcentaje, promediar_en_segundos
from .hitos import (
    buscar_primera_lectura,
    buscar_primera_salida,
    decidio_a_tiempo,
    medir_desde_el_envio,
)
from .validadores import validar_rango

UNIDAD_DURACION = "duracion"
UNIDAD_PORCENTAJE = "porcentaje"


def _tiempos_hasta(pedidos: list, buscar_hito) -> list[timedelta]:
    """Lo que tardó cada pedido que llegó a ese momento."""
    duraciones = []
    for pedido in pedidos:
        duracion = medir_desde_el_envio(pedido, buscar_hito(pedido))
        if duracion is not None:
            duraciones.append(duracion)
    return duraciones


def _lineas_de_items(despachos: list) -> list:
    """Las líneas que llevan ítems de pedidos; los equipos no cuentan como ítems."""
    lineas = []
    for despacho in despachos:
        for linea in despacho.detalles.all():
            if linea.pedido_item_id is not None:
                lineas.append(linea)
    return lineas


def _contar_por_recepcion(lineas: list, estado_recepcion: str) -> int:
    cantidad = 0
    for linea in lineas:
        if linea.estado_recepcion == estado_recepcion:
            cantidad += 1
    return cantidad


def _duracion(codigo: str, duraciones: list) -> dict:
    return {
        "codigo": codigo,
        "unidad": UNIDAD_DURACION,
        "valor": promediar_en_segundos(duraciones),
        "numerador": len(duraciones),
        "denominador": None,
    }


def _porcentaje(codigo: str, parte: int, total: int) -> dict:
    return {
        "codigo": codigo,
        "unidad": UNIDAD_PORCENTAJE,
        "valor": calcular_porcentaje(parte, total),
        "numerador": parte,
        "denominador": total,
    }


def _indicadores_de_pedidos(pedidos: list) -> list[dict]:
    """I1, I2 e I3."""
    plazos = leer_plazos_de_atencion()
    oportunos = 0
    for pedido in pedidos:
        if decidio_a_tiempo(pedido, plazos):
            oportunos += 1
    return [
        _duracion("I1", _tiempos_hasta(pedidos, buscar_primera_lectura)),
        _duracion("I2", _tiempos_hasta(pedidos, buscar_primera_salida)),
        _porcentaje("I3", oportunos, len(pedidos)),
    ]


def _indicadores_de_despachos(despachos: list) -> list[dict]:
    """I4, I5 e I6."""
    lineas = _lineas_de_items(despachos)
    conformes = _contar_por_recepcion(lineas, DespachoDetalle.CONFORME)
    faltantes = _contar_por_recepcion(lineas, DespachoDetalle.FALTANTE)
    recibidos = 0
    for despacho in despachos:
        if despacho.estado == Despacho.RECIBIDO:
            recibidos += 1
    return [
        _porcentaje("I4", conformes, len(lineas)),
        _porcentaje("I5", faltantes, len(lineas)),
        _porcentaje("I6", recibidos, len(despachos)),
    ]


def _medir_las_que_volvieron_a_operar(ordenes: list, ahora) -> list[dict]:
    """I7 va «desde el reporte hasta la operación»: las abiertas y las dadas de baja no cuentan."""
    mediciones = []
    for orden in ordenes:
        if orden.estado == OrdenMantenimiento.EN_OPERACION:
            mediciones.append(medir_tiempos_de_la_orden(orden, ahora))
    return mediciones


def _promediar_por_etapa(mediciones: list[dict]) -> list[dict]:
    """El promedio de cada etapa entre las órdenes que pasaron por ella."""
    filas = []
    for etapa in ETAPA_POR_ESTADO.values():
        duraciones = []
        for medicion in mediciones:
            for tiempo in medicion["etapas"]:
                if tiempo["etapa"] == etapa and tiempo["duracion"] is not None:
                    duraciones.append(tiempo["duracion"])
        filas.append({"etapa": etapa, "duracion": promediar_en_segundos(duraciones)})
    return filas


def _contar_por_estado(pedidos: list) -> list[dict]:
    filas = []
    for estado, _ in Pedido.ESTADOS:
        cantidad = 0
        for pedido in pedidos:
            if pedido.estado == estado:
                cantidad += 1
        filas.append({"estado": estado, "cantidad": cantidad})
    return filas


def _faltantes_de_los_pedidos(pedidos: list) -> float | None:
    """I5 de unos pedidos: de sus líneas despachadas, cuántas llegaron como faltante."""
    despachadas = 0
    faltantes = 0
    for pedido in pedidos:
        for item in pedido.items.all():
            for linea in item.envios.all():
                if linea.despacho.estado == Despacho.ANULADO:
                    continue
                despachadas += 1
                if linea.estado_recepcion == DespachoDetalle.FALTANTE:
                    faltantes += 1
    return calcular_porcentaje(faltantes, despachadas)


def _resumir_por_tipo(pedidos: list) -> list[dict]:
    """La tabla «Pedidos por tipo» de la W27."""
    filas = []
    for tipo, _ in Pedido.TIPOS:
        del_tipo = []
        for pedido in pedidos:
            if pedido.tipo == tipo:
                del_tipo.append(pedido)
        filas.append(
            {
                "tipo": tipo,
                "pedidos": len(del_tipo),
                "lectura": promediar_en_segundos(_tiempos_hasta(del_tipo, buscar_primera_lectura)),
                "atencion": promediar_en_segundos(_tiempos_hasta(del_tipo, buscar_primera_salida)),
                "faltantes": _faltantes_de_los_pedidos(del_tipo),
            }
        )
    return filas


def calcular_indicadores(desde, hasta, *, reloj: Reloj = reloj_del_sistema) -> dict:
    """HU10 CA2.1 a CA2.3. Los siete indicadores del periodo y las tablas de la W27."""
    validar_rango(desde, hasta)
    pedidos = list(ReporteRepositorio.pedidos_enviados(desde, hasta))
    despachos = list(ReporteRepositorio.despachos_realizados(desde, hasta))
    ordenes = list(ReporteRepositorio.ordenes_reportadas(desde, hasta))
    mediciones = _medir_las_que_volvieron_a_operar(ordenes, reloj.ahora())
    totales_en_mantenimiento = []
    for medicion in mediciones:
        totales_en_mantenimiento.append(medicion["total"])
    return {
        "desde": desde,
        "hasta": hasta,
        "indicadores": [
            *_indicadores_de_pedidos(pedidos),
            *_indicadores_de_despachos(despachos),
            _duracion("I7", totales_en_mantenimiento),
        ],
        "pedidos_enviados": len(pedidos),
        "pedidos_por_estado": _contar_por_estado(pedidos),
        "pedidos_por_tipo": _resumir_por_tipo(pedidos),
        "mantenimiento_por_etapa": _promediar_por_etapa(mediciones),
    }
