"""Consultas de lectura de la atención: la bandeja (CU-03.1), los ítems atendidos y sus
responsables. No guardan: guardar lo hacen los servicios."""

from django.db.models import Case, Exists, IntegerField, OuterRef, Prefetch, Q, Value, When

from apps.atencion.models import AsignacionItem
from apps.pedidos.models import (
    ConsultaItem,
    HistorialEstadoItem,
    Pedido,
    PedidoItem,
)

# Lo urgente primero; entre iguales, lo más antiguo (HU03 CA1.1 y CA1.2).
PRIORIDAD_DEL_PEDIDO = Case(
    When(tipo=Pedido.URGENTE, then=Value(0)), default=Value(1), output_field=IntegerField()
)
PRIORIDAD_DEL_ITEM = Case(
    When(pedido__tipo=Pedido.URGENTE, then=Value(0)),
    default=Value(1),
    output_field=IntegerField(),
)


class AsignacionRepositorio:
    @staticmethod
    def vigentes_del_item(item):
        return AsignacionItem.objects.filter(
            pedido_item=item, fecha_retiro__isnull=True
        ).select_related("usuario_asignado")


class BandejaRepositorio:
    """Un método por grupo de la W11. Los grupos de ítems no se repiten entre sí."""

    @staticmethod
    def pedidos_sin_leer():
        return (
            Pedido.objects.filter(estado=Pedido.ENVIADO)
            .select_related("usuario_solicitante")
            .prefetch_related("items")
            .order_by(PRIORIDAD_DEL_PEDIDO, "fecha_registro", "id")
        )

    @staticmethod
    def _items():
        consultas = ConsultaItem.objects.select_related("usuario_pregunta", "usuario_respuesta")
        return (
            PedidoItem.objects.select_related(
                "pedido", "pedido__usuario_solicitante", "unidad_medida"
            )
            .prefetch_related(Prefetch("consultas", consultas))
            .order_by(PRIORIDAD_DEL_ITEM, "pedido__fecha_registro", "id")
        )

    @classmethod
    def _registrados(cls):
        respondidas = ConsultaItem.objects.filter(
            pedido_item=OuterRef("pk"), respuesta__isnull=False
        )
        return (
            cls._items()
            .filter(estado=PedidoItem.REGISTRADO)
            .annotate(respondida=Exists(respondidas))
        )

    @classmethod
    def items_sin_decision(cls):
        return cls._registrados().filter(respondida=False, fecha_prevista__isnull=True)

    @classmethod
    def consultas_respondidas(cls):
        return cls._registrados().filter(respondida=True)

    @classmethod
    def en_consulta(cls):
        return cls._items().filter(estado=PedidoItem.EN_CONSULTA)

    @classmethod
    def postergados_vencidos(cls):
        """Volvieron a REGISTRADO al llegar su fecha y aún no se decidieron (CA6.3)."""
        return cls._registrados().filter(respondida=False, fecha_prevista__isnull=False)

    @classmethod
    def faltantes(cls):
        return cls._items().filter(estado=PedidoItem.FALTANTE)

    @classmethod
    def grupos(cls) -> dict:
        """CA1.1: {'sin_leer': pedidos, 'sin_decision': ítems, …}, cada grupo ya ordenado."""
        return {
            "sin_leer": cls.pedidos_sin_leer(),
            "sin_decision": cls.items_sin_decision(),
            "consultas_respondidas": cls.consultas_respondidas(),
            "en_consulta": cls.en_consulta(),
            "postergados_vencidos": cls.postergados_vencidos(),
            "faltantes": cls.faltantes(),
        }


class ItemsAtendidosRepositorio:
    @staticmethod
    def todos():
        """Con lo que muestran la bandeja de no enviados (W13) y «Mis encargos» (W12)."""
        cambios = HistorialEstadoItem.objects.select_related("usuario").order_by("fecha_hora", "id")
        asignaciones = AsignacionItem.objects.filter(fecha_retiro__isnull=True).select_related(
            "usuario_asignado"
        )
        return (
            PedidoItem.objects.select_related(
                "pedido", "pedido__usuario_solicitante", "unidad_medida", "motivo_no_envio"
            )
            .prefetch_related(
                Prefetch("historial", cambios), Prefetch("asignaciones", asignaciones)
            )
            .order_by(PRIORIDAD_DEL_ITEM, "pedido__fecha_necesaria", "id")
        )

    @staticmethod
    def encargados_a(consulta, usuario):
        """Lo que le toca comprar o separar: POR_COMPRAR, o EN_ALMACEN que no salió de una compra
        (lo comprado ya está listo y sale de sus encargos)."""
        suyos = AsignacionItem.objects.filter(
            usuario_asignado=usuario, fecha_retiro__isnull=True
        ).values("pedido_item_id")
        por_hacer = Q(estado=PedidoItem.POR_COMPRAR) | Q(
            estado=PedidoItem.EN_ALMACEN, fecha_hora_compra__isnull=True
        )
        return consulta.filter(por_hacer, pk__in=suyos)

    @staticmethod
    def postergados_hasta(dia):
        return PedidoItem.objects.filter(estado=PedidoItem.POSTERGADO, fecha_prevista__lte=dia)

    @staticmethod
    def proveedores_usados():
        """Sugerencias para la siguiente compra (CU-04.3 CA3.3)."""
        return (
            PedidoItem.objects.filter(proveedor__isnull=False)
            .values_list("proveedor", flat=True)
            .distinct()
            .order_by("proveedor")
        )
