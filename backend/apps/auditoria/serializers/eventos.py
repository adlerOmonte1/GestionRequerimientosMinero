from rest_framework import serializers

from apps.auditoria.models import EventoAuditoria

# Los valores que, de estar en el evento, nombran al registro afectado.
CAMPOS_QUE_NOMBRAN_UN_REGISTRO = ("username", "nombre", "placa", "parametro")


def escribir_referencia(evento: EventoAuditoria) -> str:
    """A qué se refiere el registro: el código, el usuario afectado, el nombre del dato o su
    número.

    Ejemplos: código 'ABC123' → 'ABC123'; un ingreso del usuario 1 → 'jperez'; valores
    {'nombre': 'Bocamina'} → 'Bocamina'; nada de eso, con entidad_id 9 → '#9'.
    """
    if evento.codigo_entidad:
        return evento.codigo_entidad
    username_afectado = getattr(evento, "username_afectado", None)
    if username_afectado:
        return username_afectado
    nuevos = evento.valores_nuevos or {}
    for campo in CAMPOS_QUE_NOMBRAN_UN_REGISTRO:
        if nuevos.get(campo):
            return str(nuevos[campo])
    return f"#{evento.entidad_id}"


def escribir_nombre_corto(usuario) -> str | None:
    """Como en la W28: 'Milagros Rosa' + 'Vásquez Soto' → 'M. Vásquez'. Sin usuario, None."""
    if usuario is None:
        return None
    apellidos = usuario.apellidos.split()
    if not apellidos or not usuario.nombres:
        return usuario.nombre_completo
    return f"{usuario.nombres[0]}. {apellidos[0]}"


def escribir_cambios(evento: EventoAuditoria) -> list[dict]:
    """Por cada dato del evento, su valor anterior y el nuevo (CU-09.4 CA4.2).

    Ejemplo: anteriores {'cargo': None}, nuevos {'cargo': 'Jefe'}
             → [{'campo': 'cargo', 'anterior': None, 'nuevo': 'Jefe'}].
    """
    anteriores = evento.valores_anteriores or {}
    nuevos = evento.valores_nuevos or {}
    # La base reordena las claves del JSON: se ordenan por nombre para que salgan siempre igual.
    campos = sorted(set(anteriores) | set(nuevos))

    cambios = []
    for campo in campos:
        cambios.append(
            {"campo": campo, "anterior": anteriores.get(campo), "nuevo": nuevos.get(campo)}
        )
    return cambios


class EventoAuditoriaSerializer(serializers.ModelSerializer):
    usuario_nombre = serializers.CharField(
        source="usuario.nombre_completo", default=None, read_only=True
    )
    usuario_nombre_corto = serializers.SerializerMethodField()
    referencia = serializers.SerializerMethodField()
    cambios = serializers.SerializerMethodField()

    class Meta:
        model = EventoAuditoria
        fields = [
            "id",
            "fecha_hora",
            "usuario",
            "usuario_nombre",
            "usuario_nombre_corto",
            "accion",
            "entidad",
            "entidad_id",
            "codigo_entidad",
            "referencia",
            "cambios",
            "motivo",
            "direccion_ip",
        ]
        read_only_fields = fields

    def get_usuario_nombre_corto(self, evento) -> str | None:
        return escribir_nombre_corto(evento.usuario)

    def get_referencia(self, evento) -> str:
        return escribir_referencia(evento)

    def get_cambios(self, evento) -> list[dict]:
        return escribir_cambios(evento)
