"""Serializers de los ocho catálogos base: solo formato y tipos.

Cada catálogo tiene uno de salida (lo que devuelve la API) y uno de alta (lo que acepta); la
edición usa el de alta con todos los campos opcionales. El nombre vacío o repetido lo rechaza el
servicio con el mensaje del criterio.
"""

from rest_framework import serializers

from apps.catalogos.models import (
    CategoriaItem,
    FrenteArea,
    ItemCatalogo,
    MotivoNoEnvio,
    TallerExterno,
    TipoEquipo,
    TipoVehiculo,
    UnidadMedida,
)
from apps.catalogos.repositories import CategoriaItemRepositorio, UnidadMedidaRepositorio


class UnidadMedidaSerializer(serializers.ModelSerializer):
    class Meta:
        model = UnidadMedida
        fields = ["id", "nombre", "grupo", "orden", "activo"]
        read_only_fields = fields


class UnidadMedidaCreateSerializer(serializers.Serializer):
    nombre = serializers.CharField(max_length=40, allow_blank=True)
    grupo = serializers.ChoiceField(choices=UnidadMedida.GRUPOS)
    orden = serializers.IntegerField(min_value=0, max_value=32767, required=False)


class CategoriaItemSerializer(serializers.ModelSerializer):
    class Meta:
        model = CategoriaItem
        fields = ["id", "nombre", "activo"]
        read_only_fields = fields


class CategoriaItemCreateSerializer(serializers.Serializer):
    nombre = serializers.CharField(max_length=80, allow_blank=True)


class ItemCatalogoSerializer(serializers.ModelSerializer):
    class Meta:
        model = ItemCatalogo
        fields = ["id", "nombre", "unidad_medida", "categoria_item", "activo"]
        read_only_fields = fields


class ItemCatalogoCreateSerializer(serializers.Serializer):
    """La unidad y la categoría deben estar vigentes: una desactivada no se ofrece."""

    nombre = serializers.CharField(max_length=200, allow_blank=True)
    unidad_medida = serializers.PrimaryKeyRelatedField(
        queryset=UnidadMedidaRepositorio.vigentes(), required=False, allow_null=True
    )
    categoria_item = serializers.PrimaryKeyRelatedField(
        queryset=CategoriaItemRepositorio.vigentes(), required=False, allow_null=True
    )


class MotivoNoEnvioSerializer(serializers.ModelSerializer):
    class Meta:
        model = MotivoNoEnvio
        fields = ["id", "nombre", "orden", "activo"]
        read_only_fields = fields


class MotivoNoEnvioCreateSerializer(serializers.Serializer):
    nombre = serializers.CharField(max_length=80, allow_blank=True)
    orden = serializers.IntegerField(min_value=0, max_value=32767, required=False)


class FrenteAreaSerializer(serializers.ModelSerializer):
    class Meta:
        model = FrenteArea
        fields = ["id", "nombre", "activo"]
        read_only_fields = fields


class FrenteAreaCreateSerializer(serializers.Serializer):
    nombre = serializers.CharField(max_length=80, allow_blank=True)


class TipoEquipoSerializer(serializers.ModelSerializer):
    class Meta:
        model = TipoEquipo
        fields = ["id", "nombre", "activo"]
        read_only_fields = fields


class TipoEquipoCreateSerializer(serializers.Serializer):
    nombre = serializers.CharField(max_length=60, allow_blank=True)


class TipoVehiculoSerializer(serializers.ModelSerializer):
    class Meta:
        model = TipoVehiculo
        fields = ["id", "nombre", "clase", "activo"]
        read_only_fields = fields


class TipoVehiculoCreateSerializer(serializers.Serializer):
    nombre = serializers.CharField(max_length=60, allow_blank=True)
    clase = serializers.ChoiceField(choices=TipoVehiculo.CLASES)


class TallerExternoSerializer(serializers.ModelSerializer):
    class Meta:
        model = TallerExterno
        fields = ["id", "nombre", "telefono", "direccion", "activo"]
        read_only_fields = fields


class TallerExternoCreateSerializer(serializers.Serializer):
    nombre = serializers.CharField(max_length=120, allow_blank=True)
    telefono = serializers.CharField(
        max_length=20, required=False, allow_blank=True, allow_null=True
    )
    direccion = serializers.CharField(
        max_length=200, required=False, allow_blank=True, allow_null=True
    )
