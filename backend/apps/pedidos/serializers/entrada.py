"""Lo que la API acepta: solo formato y tipos. Las reglas y sus mensajes están en el servicio."""

from django.contrib.auth import get_user_model
from rest_framework import serializers

from apps.catalogos.repositories import (
    CategoriaItemRepositorio,
    FrenteAreaRepositorio,
    UnidadMedidaRepositorio,
)
from apps.pedidos.models import Pedido


def _texto_opcional(largo: int) -> serializers.CharField:
    return serializers.CharField(
        max_length=largo, required=False, allow_blank=True, allow_null=True
    )


class ItemNuevoSerializer(serializers.Serializer):
    descripcion = serializers.CharField(max_length=200, required=False, allow_blank=True)
    cantidad = serializers.DecimalField(
        max_digits=12, decimal_places=3, required=False, allow_null=True
    )
    unidad_medida = serializers.PrimaryKeyRelatedField(
        queryset=UnidadMedidaRepositorio.vigentes(), required=False, allow_null=True
    )
    categoria_item = serializers.PrimaryKeyRelatedField(
        queryset=CategoriaItemRepositorio.vigentes(), required=False, allow_null=True
    )
    finalidad_uso = _texto_opcional(200)
    marca_preferida = _texto_opcional(80)
    medida_especificacion = _texto_opcional(80)
    equipo_destino = _texto_opcional(120)
    reemplaza_malogrado = serializers.BooleanField(required=False)
    perecible = serializers.BooleanField(required=False)
    observacion = _texto_opcional(2000)
    foto = serializers.FileField(required=False, allow_null=True)


class PedidoNuevoSerializer(serializers.Serializer):
    uuid_cliente = serializers.UUIDField()
    tipo = serializers.ChoiceField(choices=Pedido.TIPOS)
    fecha_necesaria = serializers.DateField()
    fecha_hora_dispositivo = serializers.DateTimeField(required=False)
    frente_area = serializers.PrimaryKeyRelatedField(
        queryset=FrenteAreaRepositorio.vigentes(), required=False, allow_null=True
    )
    motivo_urgencia = _texto_opcional(200)
    observacion = _texto_opcional(2000)
    canal = serializers.ChoiceField(choices=Pedido.CANALES, required=False)
    usuario_solicitante = serializers.PrimaryKeyRelatedField(
        queryset=get_user_model().objects.all(), required=False, allow_null=True
    )
    items = ItemNuevoSerializer(many=True, required=False)


class ItemsNuevosSerializer(serializers.Serializer):
    items = ItemNuevoSerializer(many=True, required=False)


class ItemCambiosSerializer(ItemNuevoSerializer):
    """PATCH: solo se envía lo que cambia, más la versión que se vio (RN22)."""

    version = serializers.IntegerField(min_value=1)


class AnulacionSerializer(serializers.Serializer):
    motivo = serializers.CharField(max_length=2000, allow_blank=True)
    version = serializers.IntegerField(min_value=1)


class RespuestaSerializer(serializers.Serializer):
    respuesta = serializers.CharField(max_length=2000, allow_blank=True)
    version = serializers.IntegerField(min_value=1)
