from rest_framework import serializers

from apps.auditoria.models import EventoAuditoria

# Los valores que, de estar en el evento, nombran al registro afectado.
CAMPOS_QUE_NOMBRAN_UN_REGISTRO = ("username", "nombre", "placa", "parametro")


def escribir_referencia(evento: EventoAuditoria) -> str:
    """A qué se refiere el registro: el código, el nombre del dato o su número.

    Ejemplos: código 'ABC123' → 'ABC123'; valores {'username': 'jperez'} → 'jperez';
    ninguno de los dos, con entidad_id 9 → '#9'.
    """
    if evento.codigo_entidad:
        return evento.codigo_entidad
    nuevos = evento.valores_nuevos or {}
    for campo in CAMPOS_QUE_NOMBRAN_UN_REGISTRO:
        if nuevos.get(campo):
            return str(nuevos[campo])
    return f"#{evento.entidad_id}"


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
    referencia = serializers.SerializerMethodField()
    cambios = serializers.SerializerMethodField()

    class Meta:
        model = EventoAuditoria
        fields = [
            "id",
            "fecha_hora",
            "usuario",
            "usuario_nombre",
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

    def get_referencia(self, evento) -> str:
        return escribir_referencia(evento)

    def get_cambios(self, evento) -> list[dict]:
        return escribir_cambios(evento)
