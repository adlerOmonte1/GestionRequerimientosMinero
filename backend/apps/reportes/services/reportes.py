"""Los cinco reportes del RF51 · HU10 · CU-10.1.

Secuencia: docs/modulos/M09-reportes/diagramas/secuencia/CU-10.1-*

Strategy: cada tipo tiene su función; agregar un reporte es sumar una fila a `REPORTES`."""

from common.reloj import Reloj, reloj_del_sistema

from .reportes_de_despachos import armar_despachos_por_vehiculo, armar_faltantes_por_despacho
from .reportes_de_mantenimiento import armar_tiempos_de_mantenimiento
from .reportes_de_pedidos import armar_pedidos_por_estado, armar_tiempos_de_lectura_y_atencion
from .tabla import Reporte
from .validadores import validar_rango

REPORTES = {
    "pedidos-por-estado": armar_pedidos_por_estado,
    "tiempos-de-lectura-y-atencion": armar_tiempos_de_lectura_y_atencion,
    "faltantes-por-despacho": armar_faltantes_por_despacho,
    "despachos-por-vehiculo": armar_despachos_por_vehiculo,
    "tiempos-de-mantenimiento": armar_tiempos_de_mantenimiento,
}
TIPOS_DE_REPORTE = tuple(REPORTES)


def generar_reporte(tipo: str, desde, hasta, *, reloj: Reloj = reloj_del_sistema) -> Reporte:
    """CU-10.1 CA1.1 a CA1.3. `tipo` es una clave de `REPORTES`."""
    validar_rango(desde, hasta)
    return REPORTES[tipo](desde, hasta, reloj.ahora())
