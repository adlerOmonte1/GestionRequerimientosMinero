"""Lo que la API devuelve de los despachos: la fila de la lista (W15 y W19), el detalle (W18), la
guía (W17) y los viajes de un vehículo (W21).

Los ítems, pedidos y usuarios se leen por sus relaciones, sin importar esas apps (D08 §4.1).
"""

from drf_spectacular.utils import extend_schema_field
from rest_framework import serializers

from apps.despachos.models import Despacho, DespachoDetalle
from apps.despachos.services.consultas import (
    calcular_cantidad_disponible,
    listar_acciones_del_despacho,
    puede_pedir_reposicion,
)

ITEM = "ITEM"
EQUIPO = "EQUIPO"


def _nombre(usuario) -> str | None:
    return usuario.nombre_completo if usuario else None


def _detalles_de_items(despacho) -> list:
    return [fila for fila in despacho.detalles.all() if fila.pedido_item_id is not None]


def _detalles_de_equipos(despacho) -> list:
    return [fila for fila in despacho.detalles.all() if fila.orden_mantenimiento_id is not None]


def _codigos_de_pedidos(despacho) -> list[str]:
    """['PED-2026-00136', 'PED-2026-00141']."""
    codigos = {fila.pedido_item.pedido.codigo for fila in _detalles_de_items(despacho)}
    return sorted(codigos)


class LineaDeDespachoSerializer(serializers.ModelSerializer):
    """Un ítem o un equipo que viaja. Los campos de uno van vacíos en el otro."""

    tipo = serializers.SerializerMethodField()
    item_id = serializers.IntegerField(source="pedido_item_id", read_only=True, allow_null=True)
    descripcion = serializers.SerializerMethodField()
    pedido_codigo = serializers.SerializerMethodField()
    orden_codigo = serializers.SerializerMethodField()
    unidad = serializers.SerializerMethodField()
    estado = serializers.SerializerMethodField()
    estado_nombre = serializers.SerializerMethodField()
    cantidad_disponible = serializers.SerializerMethodField()
    recibido_por = serializers.SerializerMethodField()
    puede_reponer = serializers.SerializerMethodField()

    class Meta:
        model = DespachoDetalle
        fields = [
            "id",
            "tipo",
            "item_id",
            "descripcion",
            "pedido_codigo",
            "orden_codigo",
            "unidad",
            "estado",
            "estado_nombre",
            "cantidad_enviada",
            "cantidad_disponible",
            "cantidad_recibida",
            "estado_recepcion",
            "comentario_recepcion",
            "fecha_recepcion",
            "recibido_por",
            "puede_reponer",
        ]
        read_only_fields = fields

    def _registro(self, detalle):
        """El ítem o la orden: los dos tienen un estado."""
        return detalle.pedido_item or detalle.orden_mantenimiento

    def get_tipo(self, detalle) -> str:
        return ITEM if detalle.pedido_item_id else EQUIPO

    def get_descripcion(self, detalle) -> str:
        if detalle.pedido_item_id is None:
            return detalle.orden_mantenimiento.equipo.nombre_visible
        item = detalle.pedido_item
        return item.descripcion_reemplazo or item.descripcion

    def get_pedido_codigo(self, detalle) -> str | None:
        return detalle.pedido_item.pedido.codigo if detalle.pedido_item_id else None

    def get_orden_codigo(self, detalle) -> str | None:
        return detalle.orden_mantenimiento.codigo if detalle.orden_mantenimiento_id else None

    def get_unidad(self, detalle) -> str | None:
        return detalle.pedido_item.unidad_medida.nombre if detalle.pedido_item_id else None

    def get_estado(self, detalle) -> str:
        return self._registro(detalle).estado

    def get_estado_nombre(self, detalle) -> str:
        return self._registro(detalle).get_estado_display()

    @extend_schema_field(serializers.DecimalField(max_digits=12, decimal_places=3))
    def get_cantidad_disponible(self, detalle) -> str:
        return f"{calcular_cantidad_disponible(detalle):.3f}"

    def get_recibido_por(self, detalle) -> str | None:
        return _nombre(detalle.usuario_recepcion)

    def get_puede_reponer(self, detalle) -> bool:
        return puede_pedir_reposicion(detalle, self.context["request"].user)


class DespachoResumenSerializer(serializers.ModelSerializer):
    estado_nombre = serializers.CharField(source="get_estado_display", read_only=True)
    placa = serializers.CharField(source="vehiculo.placa", read_only=True)
    tipo_vehiculo = serializers.CharField(source="vehiculo.tipo_vehiculo.nombre", read_only=True)
    conductor = serializers.CharField(source="chofer.nombre_completo", read_only=True)
    cantidad_items = serializers.SerializerMethodField()
    cantidad_equipos = serializers.SerializerMethodField()
    lineas = LineaDeDespachoSerializer(source="detalles", many=True, read_only=True)

    class Meta:
        model = Despacho
        fields = [
            "codigo",
            "sentido",
            "estado",
            "estado_nombre",
            "placa",
            "tipo_vehiculo",
            "conductor",
            "fecha_hora_salida",
            "fecha_hora_llegada",
            "numero_bultos",
            "motivo_sin_carga",
            "version",
            "cantidad_items",
            "cantidad_equipos",
            "lineas",
        ]
        read_only_fields = fields

    def get_cantidad_items(self, despacho) -> int:
        return len(_detalles_de_items(despacho))

    def get_cantidad_equipos(self, despacho) -> int:
        return len(_detalles_de_equipos(despacho))


class DespachoCompletoSerializer(DespachoResumenSerializer):
    """W18. La unidad minera ve el nombre del conductor, nunca su DNI ni su teléfono (CA1.5)."""

    registrado_por = serializers.CharField(
        source="usuario_registro.nombre_completo", read_only=True
    )
    anulado_por = serializers.SerializerMethodField()
    pedidos = serializers.SerializerMethodField()
    acciones = serializers.SerializerMethodField()

    class Meta(DespachoResumenSerializer.Meta):
        fields = DespachoResumenSerializer.Meta.fields + [
            "fecha_registro",
            "registrado_por",
            "observacion",
            "motivo_anulacion",
            "fecha_anulacion",
            "anulado_por",
            "pedidos",
            "acciones",
        ]
        read_only_fields = fields

    def get_anulado_por(self, despacho) -> str | None:
        return _nombre(despacho.usuario_anulacion)

    def get_pedidos(self, despacho) -> list[str]:
        return _codigos_de_pedidos(despacho)

    def get_acciones(self, despacho) -> list[str]:
        return listar_acciones_del_despacho(despacho, self.context["request"].user)


class ItemDeGuiaSerializer(serializers.Serializer):
    numero = serializers.CharField()
    descripcion = serializers.CharField()
    pedido_codigo = serializers.CharField()
    cantidad = serializers.CharField()
    unidad = serializers.CharField()


class EquipoDeGuiaSerializer(serializers.Serializer):
    numero = serializers.CharField()
    nombre = serializers.CharField()
    orden_codigo = serializers.CharField()


class GuiaSerializer(DespachoCompletoSerializer):
    """W17 · CU-05.3 CA3.1: lo que se imprime. La aplicación lo dibuja en A4; siempre sale de los
    datos vigentes del despacho (CA3.2), y el anulado se marca (CA5.5)."""

    items = serializers.SerializerMethodField()
    equipos = serializers.SerializerMethodField()

    class Meta(DespachoCompletoSerializer.Meta):
        fields = [
            "codigo",
            "sentido",
            "estado",
            "estado_nombre",
            "placa",
            "tipo_vehiculo",
            "conductor",
            "fecha_hora_salida",
            "numero_bultos",
            "registrado_por",
            "pedidos",
            "observacion",
            "motivo_sin_carga",
            "motivo_anulacion",
            "items",
            "equipos",
        ]
        read_only_fields = fields

    @extend_schema_field(ItemDeGuiaSerializer(many=True))
    def get_items(self, despacho) -> list[dict]:
        linea = LineaDeDespachoSerializer(context=self.context)
        items = []
        for numero, detalle in enumerate(_detalles_de_items(despacho), start=1):
            items.append(
                {
                    "numero": str(numero),
                    "descripcion": linea.get_descripcion(detalle),
                    "pedido_codigo": detalle.pedido_item.pedido.codigo,
                    "cantidad": f"{detalle.cantidad_enviada:.3f}",
                    "unidad": linea.get_unidad(detalle),
                }
            )
        return items

    @extend_schema_field(EquipoDeGuiaSerializer(many=True))
    def get_equipos(self, despacho) -> list[dict]:
        """HU07 CA4.6: cada equipo con el código de su orden."""
        equipos = []
        for numero, detalle in enumerate(_detalles_de_equipos(despacho), start=1):
            orden = detalle.orden_mantenimiento
            equipos.append(
                {
                    "numero": f"E{numero}",
                    "nombre": orden.equipo.nombre_visible,
                    "orden_codigo": orden.codigo,
                }
            )
        return equipos


class ViajeDelVehiculoSerializer(serializers.ModelSerializer):
    """W21 · CU-05.4 CA4.1 y CA4.3."""

    estado_nombre = serializers.CharField(source="get_estado_display", read_only=True)
    conductor = serializers.CharField(source="chofer.nombre_completo", read_only=True)

    class Meta:
        model = Despacho
        fields = [
            "codigo",
            "sentido",
            "estado",
            "estado_nombre",
            "conductor",
            "fecha_hora_salida",
            "fecha_hora_llegada",
        ]
        read_only_fields = fields
