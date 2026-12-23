"""Lo que la API devuelve de la atención: las filas de la bandeja (W11), de «Mis encargos» (W12) y
de los no enviados (W13)."""

from rest_framework import serializers

from apps.pedidos.models import Pedido, PedidoItem
from apps.pedidos.serializers import ConsultaSerializer


class PedidoSinLeerSerializer(serializers.ModelSerializer):
    solicitante = serializers.CharField(
        source="usuario_solicitante.nombre_completo", read_only=True
    )
    cantidad_items = serializers.SerializerMethodField()

    class Meta:
        model = Pedido
        fields = ["codigo", "tipo", "solicitante", "fecha_registro", "cantidad_items"]
        read_only_fields = fields

    def get_cantidad_items(self, pedido) -> int:
        return len(pedido.items.all())


class _ItemConSuPedidoSerializer(serializers.ModelSerializer):
    """Lo común: el ítem y de qué pedido es."""

    pedido_codigo = serializers.CharField(source="pedido.codigo", read_only=True)
    tipo = serializers.CharField(source="pedido.tipo", read_only=True)
    solicitante = serializers.CharField(
        source="pedido.usuario_solicitante.nombre_completo", read_only=True
    )
    fecha_registro = serializers.DateTimeField(source="pedido.fecha_registro", read_only=True)
    fecha_necesaria = serializers.DateField(source="pedido.fecha_necesaria", read_only=True)
    unidad_medida_nombre = serializers.CharField(source="unidad_medida.nombre", read_only=True)

    class Meta:
        model = PedidoItem
        fields = [
            "id",
            "version",
            "descripcion",
            "descripcion_reemplazo",
            "cantidad",
            "unidad_medida_nombre",
            "finalidad_uso",
            "estado",
            "pedido_codigo",
            "tipo",
            "solicitante",
            "fecha_registro",
            "fecha_necesaria",
            "fecha_prevista",
        ]
        read_only_fields = fields


class ItemPendienteSerializer(_ItemConSuPedidoSerializer):
    """Una fila de la bandeja, con su última consulta si la tiene."""

    consulta = serializers.SerializerMethodField()

    class Meta(_ItemConSuPedidoSerializer.Meta):
        fields = _ItemConSuPedidoSerializer.Meta.fields + ["consulta"]
        read_only_fields = fields

    def get_consulta(self, item) -> dict | None:
        consultas = list(item.consultas.all())
        return ConsultaSerializer(consultas[-1]).data if consultas else None


class BandejaSerializer(serializers.Serializer):
    """W11: los grupos de pendientes."""

    sin_leer = PedidoSinLeerSerializer(many=True)
    sin_decision = ItemPendienteSerializer(many=True)
    consultas_respondidas = ItemPendienteSerializer(many=True)
    en_consulta = ItemPendienteSerializer(many=True)
    postergados_vencidos = ItemPendienteSerializer(many=True)
    faltantes = ItemPendienteSerializer(many=True)


class ItemAtendidoSerializer(_ItemConSuPedidoSerializer):
    """Una fila de «Mis encargos» o de los no enviados, con quién la decidió y cuándo (CA5.2)."""

    motivo_no_envio_nombre = serializers.CharField(
        source="motivo_no_envio.nombre", default=None, read_only=True
    )
    decidido_por = serializers.SerializerMethodField()
    fecha_decision = serializers.SerializerMethodField()
    responsables = serializers.SerializerMethodField()

    class Meta(_ItemConSuPedidoSerializer.Meta):
        fields = _ItemConSuPedidoSerializer.Meta.fields + [
            "motivo_no_envio_nombre",
            "comentario_no_envio",
            "fecha_hora_compra",
            "proveedor",
            "decidido_por",
            "fecha_decision",
            "responsables",
        ]
        read_only_fields = fields

    def _cambio_al_estado_actual(self, item):
        """La última fila de la línea de tiempo que dejó el ítem como está."""
        cambios = [fila for fila in item.historial.all() if fila.estado_nuevo == item.estado]
        return cambios[-1] if cambios else None

    def get_decidido_por(self, item) -> str | None:
        cambio = self._cambio_al_estado_actual(item)
        if cambio is None or cambio.usuario is None:
            return None
        return cambio.usuario.nombre_completo

    def get_fecha_decision(self, item) -> str | None:
        cambio = self._cambio_al_estado_actual(item)
        if cambio is None:
            return None
        return serializers.DateTimeField().to_representation(cambio.fecha_hora)

    def get_responsables(self, item) -> list[str]:
        """El repositorio ya trae solo los vigentes."""
        return [fila.usuario_asignado.nombre_completo for fila in item.asignaciones.all()]
