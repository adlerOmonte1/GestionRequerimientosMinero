"""Consultas de pedidos. No guardan: guardar lo hacen los servicios.

Los métodos `bloquear_…` leen la fila con `FOR UPDATE` dentro de la transacción del servicio, para
comparar la versión sin que otro la cambie en medio (RN22).
"""

from django.db.models import Count, Prefetch, Q, Value

from apps.catalogos.models import Normalizar
from apps.catalogos.repositories import MotivoNoEnvioRepositorio
from apps.pedidos.models import (
    ConsultaItem,
    HistorialEstadoItem,
    HistorialEstadoPedido,
    Pedido,
    PedidoItem,
    PedidoLectura,
)

ESTADOS_QUE_IMPLICAN_RECEPCION = ("RECIBIDO", "RECIBIDO_CON_OBSERVACION", "FALTANTE")


class PedidoRepositorio:
    @staticmethod
    def todos():
        """Del más reciente al más antiguo, con lo que la lista y el detalle muestran."""
        items = PedidoItem.objects.select_related(
            "unidad_medida", "categoria_item", "motivo_no_envio", "usuario_anulacion"
        ).prefetch_related(
            Prefetch(
                "consultas",
                ConsultaItem.objects.select_related("usuario_pregunta", "usuario_respuesta"),
            ),
            # La relación la define `atencion` (asignacion_item): se lee por su nombre, sin
            # importarla, porque `pedidos` no depende de `atencion` (D08 §4.1).
            "asignaciones__usuario_asignado",
        )
        lecturas = PedidoLectura.objects.select_related("usuario")
        return (
            Pedido.objects.select_related(
                "usuario_solicitante", "usuario_registro", "usuario_anulacion", "frente_area"
            )
            .prefetch_related(Prefetch("items", items), Prefetch("lecturas", lecturas))
            .order_by("-fecha_registro", "-id")
        )

    @staticmethod
    def propios(consulta, usuario):
        """Los que el usuario pidió o registró (CA4.3 y CA8.1)."""
        return consulta.filter(Q(usuario_solicitante=usuario) | Q(usuario_registro=usuario))

    @staticmethod
    def buscar(consulta, texto: str):
        """Por código, nombre del solicitante o descripción de un ítem."""
        con_item = PedidoItem.objects.annotate(
            descripcion_normalizada=Normalizar("descripcion")
        ).filter(descripcion_normalizada__contains=Normalizar(Value(texto)))
        return consulta.filter(
            Q(codigo__icontains=texto)
            | Q(usuario_solicitante__nombres__icontains=texto)
            | Q(usuario_solicitante__apellidos__icontains=texto)
            | Q(pk__in=con_item.values("pedido_id"))
        )

    @staticmethod
    def con_consulta_abierta(consulta):
        abiertas = ConsultaItem.objects.filter(respuesta__isnull=True)
        return consulta.filter(pk__in=abiertas.values("pedido_item__pedido_id"))

    @staticmethod
    def obtener_por_uuid(uuid_cliente):
        return Pedido.objects.filter(uuid_cliente=uuid_cliente).first()

    @staticmethod
    def bloquear(pedido_id: int) -> Pedido:
        return Pedido.objects.select_for_update().get(pk=pedido_id)

    @staticmethod
    def estados_de_los_items(pedido) -> list[str]:
        return list(PedidoItem.objects.filter(pedido=pedido).values_list("estado", flat=True))

    @staticmethod
    def fue_leido(pedido) -> bool:
        return PedidoLectura.objects.filter(pedido=pedido).exists()

    @staticmethod
    def tiene_recepciones(pedido) -> bool:
        """Hubo una recepción si algún ítem pasó alguna vez a recibido o faltante."""
        return HistorialEstadoItem.objects.filter(
            pedido_item__pedido=pedido, estado_nuevo__in=ESTADOS_QUE_IMPLICAN_RECEPCION
        ).exists()

    @staticmethod
    def historial(pedido):
        return HistorialEstadoPedido.objects.filter(pedido=pedido).select_related("usuario")

    @staticmethod
    def contar_por_estado():
        return Pedido.objects.values("estado").annotate(cantidad=Count("id"))


class ItemRepositorio:
    @staticmethod
    def todos():
        return PedidoItem.objects.select_related("pedido", "unidad_medida").order_by("id")

    @staticmethod
    def bloquear(item_id: int) -> PedidoItem:
        return PedidoItem.objects.select_for_update().get(pk=item_id)

    @staticmethod
    def motivos_de_no_envio():
        """Los vigentes. `atencion` los pide aquí porque no depende de `catalogos` (D08 §4.1)."""
        return MotivoNoEnvioRepositorio.vigentes()

    @staticmethod
    def consulta_abierta(item) -> ConsultaItem | None:
        return ConsultaItem.objects.filter(pedido_item=item, respuesta__isnull=True).first()

    @staticmethod
    def historial(item):
        return HistorialEstadoItem.objects.filter(pedido_item=item).select_related("usuario")

    @staticmethod
    def historial_de_los_items(pedido):
        return HistorialEstadoItem.objects.filter(pedido_item__pedido=pedido).select_related(
            "usuario", "pedido_item"
        )
