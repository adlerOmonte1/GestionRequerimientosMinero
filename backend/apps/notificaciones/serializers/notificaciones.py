from rest_framework import serializers

from apps.notificaciones.models import Notificacion


class NotificacionSerializer(serializers.ModelSerializer):
    leida = serializers.SerializerMethodField()

    class Meta:
        model = Notificacion
        fields = ["id", "tipo", "titulo", "mensaje", "enlace", "fecha_creacion", "leida"]
        read_only_fields = fields

    def get_leida(self, notificacion: Notificacion) -> bool:
        return notificacion.fecha_lectura is not None


class MarcadasSerializer(serializers.Serializer):
    marcadas = serializers.IntegerField()
