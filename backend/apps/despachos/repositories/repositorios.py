"""Consultas de lectura de los despachos. No guardan: guardar lo hacen los servicios.

Los ítems, pedidos y usuarios se leen por sus relaciones, sin importar esas apps (D08 §4.1).
"""

from django.db.models import Prefetch, Q, Value

from apps.catalogos.models import Normalizar
from apps.despachos.models import Despacho, DespachoDetalle


class DespachoRepositorio:
    @staticmethod
    def todos():
        """Del que salió más reciente al más antiguo, con lo que la lista y el detalle muestran."""
        detalles = DespachoDetalle.objects.select_related(
            "despacho",
            "usuario_recepcion",
            "pedido_item",
            "pedido_item__pedido",
            "pedido_item__unidad_medida",
            "orden_mantenimiento",
            "orden_mantenimiento__equipo",
            "orden_mantenimiento__equipo__tipo_equipo",
        ).prefetch_related("pedido_item__derivados")
        return (
            Despacho.objects.select_related(
                "vehiculo",
                "vehiculo__tipo_vehiculo",
                "chofer",
                "usuario_registro",
                "usuario_anulacion",
            )
            .prefetch_related(Prefetch("detalles", detalles.order_by("id")))
            .order_by("-fecha_hora_salida", "-id")
        )

    @staticmethod
    def con_descripcion(consulta, texto: str):
        """Los que llevan un ítem con ese texto, sin mayúsculas ni tildes (CU-09.3 CA3.2)."""
        lineas = DespachoDetalle.objects.annotate(
            descripcion_normalizada=Normalizar("pedido_item__descripcion")
        ).filter(descripcion_normalizada__contains=Normalizar(Value(texto)))
        return consulta.filter(pk__in=lineas.values("despacho_id"))

    @staticmethod
    def buscar(consulta, texto: str, placa: str):
        """Por código, placa, ítem o equipo que viaja (W26)."""
        con_item = DespachoRepositorio.con_descripcion(Despacho.objects.all(), texto)
        con_equipo = DespachoDetalle.objects.filter(
            Q(orden_mantenimiento__equipo__tipo_equipo__nombre__icontains=texto)
            | Q(orden_mantenimiento__equipo__marca__icontains=texto)
            | Q(orden_mantenimiento__equipo__codigo_interno__icontains=texto)
        )
        condiciones = (
            Q(codigo__icontains=texto)
            | Q(pk__in=con_item.values("pk"))
            | Q(pk__in=con_equipo.values("despacho_id"))
        )
        if placa:
            condiciones |= Q(vehiculo__placa__contains=placa)
        return consulta.filter(condiciones)

    @staticmethod
    def bloquear(despacho_id: int) -> Despacho:
        return Despacho.objects.select_for_update().get(pk=despacho_id)

    @staticmethod
    def del_vehiculo(vehiculo_id: int):
        """CU-05.4 CA4.1: las salidas y llegadas de un vehículo."""
        return (
            Despacho.objects.filter(vehiculo_id=vehiculo_id)
            .select_related("chofer")
            .order_by("-fecha_hora_salida", "-id")
        )
