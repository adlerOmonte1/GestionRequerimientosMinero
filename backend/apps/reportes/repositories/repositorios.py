"""Lo que leen los reportes, filtrado por periodo. No guardan nada.

El periodo se compara por el día en hora de Lima (CG7); sin fecha, ese extremo queda abierto."""

from apps.despachos.models import Despacho
from apps.despachos.repositories import DespachoRepositorio
from apps.mantenimiento.repositories import OrdenRepositorio
from apps.pedidos.models import Pedido


def _del_periodo(consulta, campo: str, desde, hasta):
    """('fecha_registro', 1/12, None) → lo registrado desde el 1 de diciembre."""
    if desde is not None:
        consulta = consulta.filter(**{f"{campo}__date__gte": desde})
    if hasta is not None:
        consulta = consulta.filter(**{f"{campo}__date__lte": hasta})
    return consulta


class ReporteRepositorio:
    @staticmethod
    def pedidos_enviados(desde, hasta):
        """Con sus lecturas, sus decisiones y los despachos en que salió cada ítem."""
        pedidos = Pedido.objects.prefetch_related(
            "lecturas", "items__historial", "items__envios__despacho"
        )
        return _del_periodo(pedidos, "fecha_registro", desde, hasta).order_by("fecha_registro")

    @staticmethod
    def despachos_realizados(desde, hasta):
        """Los que salieron en el periodo, sin los anulados, del primero al último."""
        despachos = DespachoRepositorio.todos().exclude(estado=Despacho.ANULADO)
        despachos = _del_periodo(despachos, "fecha_hora_salida", desde, hasta)
        return despachos.order_by("fecha_hora_salida", "id")

    @staticmethod
    def ordenes_reportadas(desde, hasta):
        ordenes = _del_periodo(OrdenRepositorio.todas(), "fecha_reporte", desde, hasta)
        return ordenes.order_by("fecha_reporte", "id")
