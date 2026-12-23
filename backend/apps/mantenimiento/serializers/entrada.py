"""Lo que la API acepta: solo formato y tipos. Las reglas y sus mensajes están en el servicio."""

from django.contrib.auth import get_user_model
from rest_framework import serializers

from apps.catalogos.repositories import TallerExternoRepositorio, TipoEquipoRepositorio
from apps.mantenimiento.repositories import EquipoRepositorio


def _texto_opcional(largo: int) -> serializers.CharField:
    return serializers.CharField(
        max_length=largo, required=False, allow_blank=True, allow_null=True
    )


def _responsable() -> serializers.PrimaryKeyRelatedField:
    """CA3.1: un usuario activo."""
    return serializers.PrimaryKeyRelatedField(
        queryset=get_user_model().objects.filter(is_active=True), required=False, allow_null=True
    )


class EquipoNuevoSerializer(serializers.Serializer):
    tipo_equipo = serializers.PrimaryKeyRelatedField(
        queryset=TipoEquipoRepositorio.vigentes(), required=False, allow_null=True
    )
    marca = _texto_opcional(60)
    modelo = _texto_opcional(60)
    codigo_interno = _texto_opcional(30)
    numero_serie = _texto_opcional(60)


class FallaNuevaSerializer(serializers.Serializer):
    equipo = serializers.PrimaryKeyRelatedField(queryset=EquipoRepositorio.todos())
    falla_observada = _texto_opcional(2000)
    posible_causa = _texto_opcional(250)
    fecha_falla = serializers.DateField(required=False, allow_null=True)
    detiene_operacion = serializers.BooleanField(required=False, allow_null=True, default=None)
    foto = serializers.FileField(required=False, allow_null=True)


class CambioDeEtapaSerializer(serializers.Serializer):
    version = serializers.IntegerField()
    evento = serializers.CharField(max_length=40, required=False, allow_blank=True)
    comentario = _texto_opcional(2000)
    taller_externo = serializers.PrimaryKeyRelatedField(
        queryset=TallerExternoRepositorio.todos(), required=False, allow_null=True
    )
    responsable = _responsable()
    responsable_tercero = _texto_opcional(120)


class BajaSerializer(serializers.Serializer):
    version = serializers.IntegerField()
    motivo = _texto_opcional(2000)
    responsable = _responsable()
    responsable_tercero = _texto_opcional(120)
