"""Serializers de la sesión (CU-01.1 y CU-01.3)."""

from rest_framework import serializers

from apps.cuentas.models import Usuario


class InicioSesionSerializer(serializers.Serializer):
    username = serializers.CharField(max_length=50)
    clave = serializers.CharField(max_length=128, write_only=True, trim_whitespace=False)


class CambiarClaveSerializer(serializers.Serializer):
    clave_actual = serializers.CharField(max_length=128, write_only=True, trim_whitespace=False)
    clave_nueva = serializers.CharField(max_length=128, write_only=True, trim_whitespace=False)


class SesionActualSerializer(serializers.ModelSerializer):
    """Lo que necesitan el menú y los guards del frontend.

    Quién es, su perfil y si debe cambiar la clave.
    """

    rol = serializers.CharField(source="rol.nombre", read_only=True)
    ultimo_acceso = serializers.DateTimeField(source="last_login", read_only=True)

    class Meta:
        model = Usuario
        fields = [
            "id",
            "username",
            "nombres",
            "apellidos",
            "cargo",
            "rol",
            "debe_cambiar_clave",
            "ultimo_acceso",
        ]
        read_only_fields = fields
