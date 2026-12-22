"""Lo que la API acepta en la atención: solo formato y tipos. Las reglas y sus mensajes están en
los servicios."""

from django.contrib.auth import get_user_model
from rest_framework import serializers

from apps.pedidos.repositories import ItemRepositorio
from apps.pedidos.services.estados import DECISIONES


def _texto_opcional(largo: int) -> serializers.CharField:
    return serializers.CharField(
        max_length=largo, required=False, allow_blank=True, allow_null=True
    )


def _responsables_elegidos(**opciones) -> serializers.PrimaryKeyRelatedField:
    """Cualquier usuario existente: que sea de la oficina y esté activo lo revisa el servicio."""
    return serializers.PrimaryKeyRelatedField(
        queryset=get_user_model().objects.all(), many=True, **opciones
    )


class DatosDeDecisionSerializer(serializers.Serializer):
    """Los datos de una decisión; cada opción usa los suyos (tabla de la API)."""

    opcion = serializers.ChoiceField(choices=DECISIONES)
    responsables = _responsables_elegidos(required=False)
    sustituto = _texto_opcional(200)
    forma = serializers.ChoiceField(choices=("COMPRAR", "STOCK"), required=False)
    pregunta = _texto_opcional(2000)
    motivo_no_envio = serializers.PrimaryKeyRelatedField(
        queryset=ItemRepositorio.motivos_de_no_envio(), required=False, allow_null=True
    )
    comentario = _texto_opcional(2000)
    motivo_postergacion = _texto_opcional(200)
    fecha_prevista = serializers.DateField(required=False, allow_null=True)


class ParteSerializer(DatosDeDecisionSerializer):
    cantidad = serializers.DecimalField(
        max_digits=12, decimal_places=3, required=False, allow_null=True
    )


class DecisionSerializer(DatosDeDecisionSerializer):
    partes = ParteSerializer(many=True, required=False)
    version = serializers.IntegerField(min_value=1)


class AsignacionSerializer(serializers.Serializer):
    responsables = _responsables_elegidos(allow_empty=True)
    version = serializers.IntegerField(min_value=1)


class CompraSerializer(serializers.Serializer):
    fecha_hora_compra = serializers.DateTimeField(required=False, allow_null=True)
    proveedor = _texto_opcional(120)
    version = serializers.IntegerField(min_value=1)


class ComentarioSerializer(serializers.Serializer):
    comentario = serializers.CharField(max_length=2000, allow_blank=True)
    version = serializers.IntegerField(min_value=1)
