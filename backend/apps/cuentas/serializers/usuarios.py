"""Serializers de usuarios: solo formato y tipos.

Ninguno acepta contraseña ni estado; la edición tampoco acepta el nombre de usuario.
"""

from rest_framework import serializers

from apps.cuentas.models import Rol, Usuario


class UsuarioSerializer(serializers.ModelSerializer):
    """Lo que ve el Administrador en W29. Nunca incluye la contraseña, ni cifrada."""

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
            "is_active",
            "ultimo_acceso",
            "date_joined",
            "intentos_fallidos",
            "bloqueado_hasta",
            "debe_cambiar_clave",
        ]
        read_only_fields = fields


class UsuarioOpcionSerializer(serializers.ModelSerializer):
    """Lo mínimo para elegir a una persona (W10 y W14): no expone el nombre de usuario."""

    nombre = serializers.CharField(source="nombre_completo", read_only=True)
    rol = serializers.CharField(source="rol.nombre", read_only=True)

    class Meta:
        model = Usuario
        fields = ["id", "nombre", "cargo", "rol"]
        read_only_fields = fields


class UsuarioCreateSerializer(serializers.Serializer):
    username = serializers.CharField(max_length=50)
    nombres = serializers.CharField(max_length=100)
    apellidos = serializers.CharField(max_length=100)
    rol = serializers.ChoiceField(choices=Rol.OPCIONES)
    cargo = serializers.CharField(max_length=80, required=False, allow_blank=True)


class UsuarioUpdateSerializer(serializers.Serializer):
    """Solo estos campos: lo demás que llegue en el cuerpo se ignora."""

    nombres = serializers.CharField(max_length=100, required=False)
    apellidos = serializers.CharField(max_length=100, required=False)
    cargo = serializers.CharField(max_length=80, required=False, allow_blank=True, allow_null=True)
    rol = serializers.ChoiceField(choices=Rol.OPCIONES, required=False)


class UsuarioConClaveTemporalSerializer(serializers.Serializer):
    """Respuesta de crear y de restablecer: la clave temporal se muestra una sola vez."""

    usuario = UsuarioSerializer()
    clave_temporal = serializers.CharField()
