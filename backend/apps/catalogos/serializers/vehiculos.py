from rest_framework import serializers

from apps.catalogos.models import Chofer, Vehiculo
from apps.catalogos.repositories import TipoVehiculoRepositorio


class ConductorSerializer(serializers.ModelSerializer):
    """Como lo ve la Oficina, con DNI y teléfono (RNF13: la unidad minera no los ve)."""

    class Meta:
        model = Chofer
        fields = ["id", "nombres", "apellidos", "dni", "telefono"]
        read_only_fields = fields


class VehiculoSerializer(serializers.ModelSerializer):
    tipo_vehiculo_nombre = serializers.CharField(source="tipo_vehiculo.nombre", read_only=True)
    clase = serializers.CharField(read_only=True)
    conductor = ConductorSerializer(source="chofer_habitual", read_only=True)

    class Meta:
        model = Vehiculo
        fields = [
            "id",
            "placa",
            "tipo_vehiculo",
            "tipo_vehiculo_nombre",
            "clase",
            "titularidad",
            "propietario",
            "conductor",
            "observacion",
            "activo",
        ]
        read_only_fields = fields


class ConductorCreateSerializer(serializers.Serializer):
    nombres = serializers.CharField(max_length=80, allow_blank=True)
    apellidos = serializers.CharField(max_length=80, allow_blank=True)
    dni = serializers.CharField(max_length=20, required=False, allow_blank=True, allow_null=True)
    telefono = serializers.CharField(
        max_length=15, required=False, allow_blank=True, allow_null=True
    )


class VehiculoCreateSerializer(serializers.Serializer):
    """El tipo debe estar vigente. La placa y el propietario los valida el servicio (CA1.2 y
    CA1.3)."""

    placa = serializers.CharField(max_length=30)
    tipo_vehiculo = serializers.PrimaryKeyRelatedField(queryset=TipoVehiculoRepositorio.vigentes())
    titularidad = serializers.ChoiceField(choices=Vehiculo.TITULARIDADES)
    propietario = serializers.CharField(
        max_length=120, required=False, allow_blank=True, allow_null=True
    )
    observacion = serializers.CharField(
        max_length=250, required=False, allow_blank=True, allow_null=True
    )
    conductor = ConductorCreateSerializer()
