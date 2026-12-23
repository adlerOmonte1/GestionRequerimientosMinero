"""Lo que se calcula al mostrar un despacho · HU05 · CU-05.2 · W18."""

from decimal import Decimal

from common.permisos import puede_ajustar_la_salida, puede_anular_el_despacho

from .estados import esta_en_camino_sin_recepciones


def _sumar_linea(item) -> Decimal:
    """La cantidad de una línea y de las que salieron al dividirla. Un saldo de 8 que después se
    dividió en 3 y 5 sigue sumando 8. La reposición no cuenta: es un pedido nuevo."""
    total = item.cantidad
    for derivado in item.derivados.all():
        if derivado.tipo_origen != "REPOSICION":
            total += _sumar_linea(derivado)
    return total


def calcular_cantidad_disponible(detalle) -> Decimal:
    """HU05 CA2.3: cuánto había en almacén al despachar. Se enviaron 6 y quedaron 4 → 10."""
    total = detalle.cantidad_enviada
    if detalle.pedido_item_id is None:
        return total
    for derivado in detalle.pedido_item.derivados.all():
        nacio_con_el_despacho = derivado.fecha_registro == detalle.despacho.fecha_registro
        if derivado.tipo_origen == "DIVISION_DESPACHO" and nacio_con_el_despacho:
            total += _sumar_linea(derivado)
    return total


def listar_acciones_del_despacho(despacho, usuario) -> list[str]:
    """HU05 CA2.8 y CA5.1 · HU06 CA1.1: lo que este usuario puede hacer ahora. Quien lo registró,
    recién salido → ['confirmar_salida', 'anular']."""
    acciones = []
    if despacho.estado == "EN_TRANSITO" and usuario.tiene_rol(despacho.sede_que_recibe):
        acciones.append("recibir")
    if esta_en_camino_sin_recepciones(despacho):
        if puede_ajustar_la_salida(usuario, despacho):
            acciones.append("confirmar_salida")
        if puede_anular_el_despacho(usuario, despacho):
            acciones.append("anular")
    return acciones


def puede_pedir_reposicion(detalle, usuario) -> bool:
    """HU06 CA3.1 y CA3.4: lo observado, sin reposición pedida, para quien lo recibe."""
    item = detalle.pedido_item
    if item is None or item.estado != "RECIBIDO_CON_OBSERVACION":
        return False
    if not usuario.tiene_rol(detalle.despacho.sede_que_recibe):
        return False
    return not any(derivado.tipo_origen == "REPOSICION" for derivado in item.derivados.all())
