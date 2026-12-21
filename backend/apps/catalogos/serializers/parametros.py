from rest_framework import serializers

from apps.catalogos.models import ParametroSistema


class ParametroSerializer(serializers.ModelSerializer):
    class Meta:
        model = ParametroSistema
        fields = [
            "clave",
            "valor",
            "tipo_dato",
            "descripcion",
            "fecha_actualizacion",
            "usuario_actualizacion",
        ]
        read_only_fields = fields


class ParametroUpdateSerializer(serializers.Serializer):
    """Solo el valor: la clave va en la ruta. El vacío, el cero o el negativo los rechaza el
    servicio con un mensaje claro (CU-01.6 CA6.2)."""

    valor = serializers.CharField(max_length=200, allow_blank=True)
