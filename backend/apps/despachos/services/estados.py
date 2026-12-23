"""Estados del despacho · HU05 · CU-05.5 · D03 §8.4, D08 figura 17.

No se agregan transiciones sin cambiar antes el D03."""

from common.excepciones import TransicionNoPermitida

# (estado de origen, evento): estado de destino
TRANSICIONES_DEL_DESPACHO = {
    ("EN_TRANSITO", "completar"): "RECIBIDO",  # ya no queda nada por recibir
    ("EN_TRANSITO", "anular"): "ANULADO",
}

MENSAJE_TRANSICION = "El despacho ya no está en tránsito: recárguelo."
MENSAJE_CON_RECEPCION = "El despacho ya tiene algo recibido: no se puede anular ni ajustar."


def siguiente_estado_del_despacho(estado: str, evento: str) -> str:
    """HU05 CA5.1 y CA5.2. ('EN_TRANSITO', 'anular') → 'ANULADO'; si el D03 no lo permite, 409."""
    destino = TRANSICIONES_DEL_DESPACHO.get((estado, evento))
    if destino is None:
        raise TransicionNoPermitida(MENSAJE_TRANSICION)
    return destino


def esta_en_camino_sin_recepciones(despacho) -> bool:
    """HU05 CA2.8 y CA5.2: la llegada se anota con la primera recepción."""
    return despacho.estado == "EN_TRANSITO" and despacho.fecha_hora_llegada is None


def exigir_que_no_haya_recepciones(despacho) -> None:
    """HU05 CA2.8 y CA5.2. Con algo recibido, o si ya no está en tránsito, 409."""
    if despacho.estado != "EN_TRANSITO":
        raise TransicionNoPermitida(MENSAJE_TRANSICION)
    if despacho.fecha_hora_llegada is not None:
        raise TransicionNoPermitida(MENSAJE_CON_RECEPCION)
