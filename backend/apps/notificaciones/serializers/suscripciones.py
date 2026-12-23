"""La suscripción tal como la da el navegador (`PushSubscription.toJSON()`)."""

from rest_framework import serializers


class ClavesDelNavegadorSerializer(serializers.Serializer):
    p256dh = serializers.CharField(max_length=200)
    auth = serializers.CharField(max_length=100)


class SuscripcionSerializer(serializers.Serializer):
    endpoint = serializers.CharField(max_length=2000)
    keys = ClavesDelNavegadorSerializer()


class ClavePublicaSerializer(serializers.Serializer):
    clave_publica = serializers.CharField(allow_null=True)
