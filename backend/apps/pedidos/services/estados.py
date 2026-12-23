"""Estados del ítem · HU02 · CU-02.6 y CU-02.7 · D03 §8.1, D08 figura 14.

No se agregan transiciones sin cambiar antes el D03. Los pedidos usan «responder» y «anular»; la
atención (módulo 5) y los despachos (módulo 8) usan las demás."""

from common.excepciones import TransicionNoPermitida

# (estado de origen, evento): estado de destino
TRANSICIONES_DEL_ITEM = {
    ("REGISTRADO", "consultar"): "EN_CONSULTA",
    ("EN_CONSULTA", "responder"): "REGISTRADO",
    ("REGISTRADO", "comprar"): "POR_COMPRAR",
    ("REGISTRADO", "stock"): "EN_ALMACEN",
    ("REGISTRADO", "postergar"): "POSTERGADO",
    ("REGISTRADO", "no_enviar"): "NO_ENVIADO",
    ("POSTERGADO", "llegar_fecha"): "REGISTRADO",
    ("NO_ENVIADO", "reevaluar"): "REGISTRADO",
    ("POR_COMPRAR", "marcar_comprado"): "EN_ALMACEN",
    ("POR_COMPRAR", "postergar"): "POSTERGADO",
    ("POR_COMPRAR", "no_enviar"): "NO_ENVIADO",
    ("POR_COMPRAR", "revertir"): "REGISTRADO",
    ("EN_ALMACEN", "revertir"): "REGISTRADO",
    ("POSTERGADO", "revertir"): "REGISTRADO",
    ("EN_ALMACEN", "despachar"): "DESPACHADO",
    ("DESPACHADO", "anular_despacho"): "EN_ALMACEN",
    ("DESPACHADO", "recibir"): "RECIBIDO",
    ("DESPACHADO", "observar"): "RECIBIDO_CON_OBSERVACION",
    ("DESPACHADO", "faltar"): "FALTANTE",
    ("FALTANTE", "decidir_de_nuevo"): "REGISTRADO",
    ("REGISTRADO", "anular"): "ANULADO",
    ("EN_CONSULTA", "anular"): "ANULADO",
    ("POR_COMPRAR", "anular"): "ANULADO",
    ("EN_ALMACEN", "anular"): "ANULADO",
    ("POSTERGADO", "anular"): "ANULADO",
    ("FALTANTE", "anular"): "ANULADO",
}

# Las siete decisiones de atención (RF16, D08 §5.2) y en qué estados se puede tomar cada una.
DECISIONES = (
    "COMPRAR",
    "STOCK",
    "PARCIAL",
    "REEMPLAZO",
    "POSTERGAR",
    "CONSULTAR",
    "NO_ENVIAR",
)
DECISIONES_POR_ESTADO = {
    "REGISTRADO": DECISIONES,
    "FALTANTE": DECISIONES,  # primero vuelve a REGISTRADO («Se decide de nuevo»)
    "POR_COMPRAR": ("POSTERGAR", "NO_ENVIAR"),  # no se consiguió hoy, o no se consigue
}
# Los eventos con los que la oficina decide qué hacer con un ítem (indicador I3 del D02).
EVENTOS_DE_DECISION = ("comprar", "stock", "postergar", "no_enviar", "consultar")
ESTADOS_CON_RESPONSABLES = ("POR_COMPRAR", "EN_ALMACEN")  # RF17, HU04 CA2.1

MENSAJE_ITEM_DESPACHADO = (
    "Un ítem despachado no se anula: lo que llegue se registra en la recepción."
)
MENSAJE_TRANSICION = "El ítem ya cambió de estado: recargue el pedido."


def siguiente_estado_del_item(estado: str, evento: str) -> str:
    """CU-02.6 y CU-02.7. Ejemplo: ('EN_CONSULTA', 'responder') → 'REGISTRADO'. Si el D03 no lo
    permite, 409.
    """
    destino = TRANSICIONES_DEL_ITEM.get((estado, evento))
    if destino is not None:
        return destino
    if evento == "anular" and estado == "DESPACHADO":
        raise TransicionNoPermitida(MENSAJE_ITEM_DESPACHADO)
    raise TransicionNoPermitida(MENSAJE_TRANSICION)


def decisiones_posibles(estado: str) -> tuple[str, ...]:
    """HU04 CA1.9. 'POR_COMPRAR' → ('POSTERGAR', 'NO_ENVIAR'); 'EN_ALMACEN' → ()."""
    return DECISIONES_POR_ESTADO.get(estado, ())
