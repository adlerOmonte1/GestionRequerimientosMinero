"""Lo que la API recibe de los despachos: solo formato. Las reglas están en los servicios."""

from rest_framework import serializers

from apps.catalogos.repositories import ChoferRepositorio, VehiculoRepositorio
from apps.despachos.models import Despacho, DespachoDetalle
from apps.mantenimiento.repositories import OrdenRepositorio

# Lo que puede elegir quien recibe: «pendiente» es no enviar la línea.
COMO_PUEDE_LLEGAR = [
    opcion
    for opcion in DespachoDetalle.ESTADOS_DE_RECEPCION
    if opcion[0] != DespachoDetalle.PENDIENTE
]


class ItemADespacharSerializer(serializers.Serializer):
    pedido_item_id = serializers.IntegerField(min_value=1)
    cantidad_enviada = serializers.DecimalField(max_digits=12, decimal_places=3)


class DespachoCreateSerializer(serializers.Serializer):
    sentido = serializers.ChoiceField(choices=Despacho.SENTIDOS)
    vehiculo = serializers.PrimaryKeyRelatedField(queryset=VehiculoRepositorio.vigentes())
    chofer = serializers.PrimaryKeyRelatedField(
        queryset=ChoferRepositorio.vigentes(), required=False, allow_null=True
    )
    fecha_hora_salida = serializers.DateTimeField()
    numero_bultos = serializers.IntegerField(
        min_value=0, max_value=32767, required=False, allow_null=True
    )
    observacion = serializers.CharField(required=False, allow_blank=True, allow_null=True)
    motivo_sin_carga = serializers.CharField(
        max_length=200, required=False, allow_blank=True, allow_null=True
    )
    items = ItemADespacharSerializer(many=True, required=False)
    equipos = serializers.SlugRelatedField(
        slug_field="codigo", queryset=OrdenRepositorio.todas(), many=True, required=False
    )


class SalidaSerializer(serializers.Serializer):
    version = serializers.IntegerField(min_value=1)
    fecha_hora_salida = serializers.DateTimeField()


class LineaRecibidaSerializer(serializers.Serializer):
    detalle = serializers.IntegerField(min_value=1)
    cantidad_recibida = serializers.DecimalField(max_digits=12, decimal_places=3, min_value=0)
    estado_recepcion = serializers.ChoiceField(choices=COMO_PUEDE_LLEGAR)
    comentario = serializers.CharField(required=False, allow_blank=True, allow_null=True)


class RecepcionSerializer(serializers.Serializer):
    version = serializers.IntegerField(min_value=1)
    lineas = LineaRecibidaSerializer(many=True, allow_empty=True)


class ReposicionSerializer(serializers.Serializer):
    reponer = serializers.IntegerField(min_value=1)


class AnulacionDeDespachoSerializer(serializers.Serializer):
    version = serializers.IntegerField(min_value=1)
    motivo = serializers.CharField(allow_blank=True)
