"""Estados de la orden de mantenimiento · HU07 · CU-07.2 · D03 §8.2, D08 figura 16.

No se agregan transiciones sin cambiar antes el D03. Los cambios de etapa y la baja son del
módulo 7; «despachar», «recibir» y «anular_despacho» los aplica el despacho (módulo 8)."""

from common.excepciones import TransicionNoPermitida
from common.permisos import OFICINA, UNIDAD_MINERA

# (estado de origen, evento): estado de destino
TRANSICIONES_DE_LA_ORDEN = {
    ("REPORTADO", "resolver_en_mina"): "EN_OPERACION",
    ("REPORTADO", "despachar"): "EN_TRASLADO_A_OFICINA",
    ("EN_TRASLADO_A_OFICINA", "recibir"): "EN_OFICINA",
    ("EN_TRASLADO_A_OFICINA", "anular_despacho"): "REPORTADO",
    ("EN_OFICINA", "entregar_al_taller"): "EN_TALLER",
    ("EN_OFICINA", "no_requiere_taller"): "EN_ALMACEN",
    ("EN_OFICINA", "dar_de_baja"): "DADO_DE_BAJA",
    ("EN_TALLER", "recoger_del_taller"): "EN_ALMACEN",
    ("EN_TALLER", "dar_de_baja"): "DADO_DE_BAJA",
    ("EN_ALMACEN", "despachar"): "EN_TRASLADO_A_MINA",
    ("EN_TRASLADO_A_MINA", "anular_despacho"): "EN_ALMACEN",
    ("EN_TRASLADO_A_MINA", "recibir"): "EN_OPERACION",
}

# Quién registra cada evento que no viene de un despacho (tabla del D03 §8.2), en el orden en que
# se ofrecen en la pantalla.
PERFIL_DEL_EVENTO = {
    "entregar_al_taller": OFICINA,
    "no_requiere_taller": OFICINA,
    "recoger_del_taller": OFICINA,
    "resolver_en_mina": UNIDAD_MINERA,
    "dar_de_baja": OFICINA,
}
EVENTOS_DE_CAMBIO_DE_ETAPA = (
    "resolver_en_mina",
    "entregar_al_taller",
    "no_requiere_taller",
    "recoger_del_taller",
)
EVENTOS_CON_COMENTARIO = ("resolver_en_mina", "no_requiere_taller")  # CA2.3 y CA2.4
EVENTOS_CON_RESPONSABLE = ("entregar_al_taller", "recoger_del_taller")  # CA3.3

MENSAJE_TRANSICION = "La orden no admite este cambio en la etapa en que está: recárguela."


def siguiente_estado_de_la_orden(estado: str, evento: str) -> str:
    """HU07 CA2.1 y CA2.2. ('EN_OFICINA', 'entregar_al_taller') → 'EN_TALLER'; si el D03 no lo
    permite, 409."""
    destino = TRANSICIONES_DE_LA_ORDEN.get((estado, evento))
    if destino is None:
        raise TransicionNoPermitida(MENSAJE_TRANSICION)
    return destino


def listar_acciones_disponibles(estado: str, usuario) -> list[str]:
    """HU07 CA2.1: lo que este usuario puede registrar ahora. La Oficina en 'EN_TALLER' →
    ['recoger_del_taller', 'dar_de_baja']."""
    acciones = []
    for evento, perfil in PERFIL_DEL_EVENTO.items():
        if (estado, evento) in TRANSICIONES_DE_LA_ORDEN and usuario.tiene_rol(perfil):
            acciones.append(evento)
    return acciones
