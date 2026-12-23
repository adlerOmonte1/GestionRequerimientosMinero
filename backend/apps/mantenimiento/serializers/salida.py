"""Lo que la API devuelve: el equipo, la fila de la lista (W22), el detalle de la orden (W24), la
ubicación (CU-07.8) y los tiempos (CU-07.7)."""

from drf_spectacular.utils import extend_schema_field
from rest_framework import serializers

from apps.mantenimiento.models import Equipo, HistorialEstadoOrden, OrdenMantenimiento
from apps.mantenimiento.services.consultas import nombrar_responsable
from apps.mantenimiento.services.estados import listar_acciones_disponibles
from apps.mantenimiento.services.tiempos import calcular_tiempo_fuera_de_operacion
from common.reloj import reloj_del_sistema


def _nombre(usuario) -> str | None:
    return usuario.nombre_completo if usuario else None


def _en_segundos(duracion) -> int | None:
    """timedelta(hours=1) → 3600; sin tiempo, None (CA7.3)."""
    if duracion is None:
        return None
    return int(duracion.total_seconds())


class OrdenAbiertaSerializer(serializers.Serializer):
    codigo = serializers.CharField()
    estado = serializers.CharField()


class EquipoSerializer(serializers.ModelSerializer):
    nombre = serializers.CharField(source="nombre_visible", read_only=True)
    tipo_equipo_nombre = serializers.CharField(source="tipo_equipo.nombre", read_only=True)
    orden_abierta = serializers.SerializerMethodField()

    class Meta:
        model = Equipo
        fields = [
            "id",
            "nombre",
            "tipo_equipo",
            "tipo_equipo_nombre",
            "marca",
            "modelo",
            "codigo_interno",
            "numero_serie",
            "activo",
            "fecha_baja",
            "motivo_baja",
            "orden_abierta",
        ]
        read_only_fields = fields

    @extend_schema_field(OrdenAbiertaSerializer(allow_null=True))
    def get_orden_abierta(self, equipo):
        """Para no elegir en W23 un equipo que ya se reportó (CA1.3)."""
        abiertas = getattr(equipo, "ordenes_abiertas", [])
        if not abiertas:
            return None
        return OrdenAbiertaSerializer(abiertas[0]).data


class OrdenResumenSerializer(serializers.ModelSerializer):
    equipo_nombre = serializers.CharField(source="equipo.nombre_visible", read_only=True)
    fuera_de_operacion_segundos = serializers.SerializerMethodField()

    class Meta:
        model = OrdenMantenimiento
        fields = [
            "codigo",
            "equipo",
            "equipo_nombre",
            "falla_observada",
            "fecha_reporte",
            "detiene_operacion",
            "estado",
            "fecha_cierre",
            "version",
            "fuera_de_operacion_segundos",
        ]
        read_only_fields = fields

    def get_fuera_de_operacion_segundos(self, orden) -> int:
        duracion = calcular_tiempo_fuera_de_operacion(orden, reloj_del_sistema.ahora())
        return _en_segundos(duracion)


class HistorialDeOrdenSerializer(serializers.ModelSerializer):
    usuario = serializers.SerializerMethodField()
    responsable = serializers.SerializerMethodField()
    taller = serializers.CharField(source="taller_externo.nombre", default=None, read_only=True)

    class Meta:
        model = HistorialEstadoOrden
        fields = [
            "estado_anterior",
            "estado_nuevo",
            "evento",
            "comentario",
            "fecha_hora",
            "usuario",
            "responsable",
            "taller",
            "despacho_id",
        ]
        read_only_fields = fields

    def get_usuario(self, entrada) -> str | None:
        return _nombre(entrada.usuario)

    def get_responsable(self, entrada) -> str | None:
        return _nombre(entrada.usuario_responsable) or entrada.responsable_tercero


class OrdenDetalleSerializer(OrdenResumenSerializer):
    taller_nombre = serializers.CharField(
        source="taller_externo.nombre", default=None, read_only=True
    )
    reportado_por = serializers.SerializerMethodField()
    responsable = serializers.SerializerMethodField()
    tiene_foto = serializers.SerializerMethodField()
    historial = HistorialDeOrdenSerializer(many=True, read_only=True)
    acciones = serializers.SerializerMethodField()

    class Meta(OrdenResumenSerializer.Meta):
        fields = [
            *OrdenResumenSerializer.Meta.fields,
            "posible_causa",
            "fecha_falla",
            "tiene_foto",
            "taller_externo",
            "taller_nombre",
            "comentario_recojo",
            "reportado_por",
            "responsable",
            "historial",
            "acciones",
        ]
        read_only_fields = fields

    def get_reportado_por(self, orden) -> str:
        return orden.usuario_reporta.nombre_completo

    def get_responsable(self, orden) -> str | None:
        return nombrar_responsable(orden)

    def get_tiene_foto(self, orden) -> bool:
        return bool(orden.foto)

    def get_acciones(self, orden) -> list[str]:
        """Lo que quien consulta puede registrar ahora; la pantalla no repite la tabla."""
        return listar_acciones_disponibles(orden.estado, self.context["request"].user)


class UbicacionSerializer(serializers.Serializer):
    codigo = serializers.CharField(source="orden.codigo")
    estado = serializers.CharField(source="orden.estado")
    detiene_operacion = serializers.BooleanField(source="orden.detiene_operacion")
    equipo = serializers.IntegerField(source="orden.equipo_id")
    equipo_nombre = serializers.CharField(source="orden.equipo.nombre_visible")
    tipo_equipo = serializers.IntegerField(source="orden.equipo.tipo_equipo_id")
    ubicacion = serializers.CharField()
    taller_nombre = serializers.CharField(
        source="orden.taller_externo.nombre", default=None, allow_null=True
    )
    responsable = serializers.CharField(allow_null=True)
    fuera_de_operacion_segundos = serializers.SerializerMethodField()

    def get_fuera_de_operacion_segundos(self, fila) -> int:
        return _en_segundos(fila["fuera_de_operacion"])


class EtapaSerializer(serializers.Serializer):
    etapa = serializers.CharField()
    segundos = serializers.SerializerMethodField()
    en_curso = serializers.BooleanField()

    def get_segundos(self, etapa) -> int | None:
        return _en_segundos(etapa["duracion"])


class TiemposSerializer(serializers.Serializer):
    total_segundos = serializers.SerializerMethodField()
    en_curso = serializers.BooleanField()
    etapas = EtapaSerializer(many=True)

    def get_total_segundos(self, medidos) -> int:
        return _en_segundos(medidos["total"])
