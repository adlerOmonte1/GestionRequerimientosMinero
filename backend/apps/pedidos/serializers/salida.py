"""Lo que la API devuelve de un pedido: la fila de la lista (W07) y el detalle (W08)."""

from rest_framework import serializers

from apps.pedidos.models import ConsultaItem, Pedido, PedidoItem
from apps.pedidos.services.acciones import acciones_del_item, acciones_del_pedido

ITEMS_EN_EL_RESUMEN = 2


def _nombre(usuario) -> str | None:
    return usuario.nombre_completo if usuario else None


def _nombre_corto(usuario) -> str:
    """'Milagros Rosa' + 'Vásquez Soto' → 'M. Vásquez'."""
    apellidos = usuario.apellidos.split()
    if not apellidos or not usuario.nombres:
        return usuario.nombre_completo
    return f"{usuario.nombres[0]}. {apellidos[0]}"


class ConsultaSerializer(serializers.ModelSerializer):
    pregunto = serializers.SerializerMethodField()
    respondio = serializers.SerializerMethodField()

    class Meta:
        model = ConsultaItem
        fields = [
            "id",
            "pregunta",
            "pregunto",
            "fecha_pregunta",
            "respuesta",
            "respondio",
            "fecha_respuesta",
        ]
        read_only_fields = fields

    def get_pregunto(self, consulta) -> str:
        return consulta.usuario_pregunta.nombre_completo

    def get_respondio(self, consulta) -> str | None:
        return _nombre(consulta.usuario_respuesta)


class ItemSerializer(serializers.ModelSerializer):
    unidad_medida_nombre = serializers.CharField(source="unidad_medida.nombre", read_only=True)
    motivo_no_envio_nombre = serializers.CharField(
        source="motivo_no_envio.nombre", default=None, read_only=True
    )
    tiene_foto = serializers.SerializerMethodField()
    anulado_por = serializers.SerializerMethodField()
    consultas = ConsultaSerializer(many=True, read_only=True)
    responsables = serializers.SerializerMethodField()

    class Meta:
        model = PedidoItem
        fields = [
            "id",
            "descripcion",
            "cantidad",
            "unidad_medida",
            "unidad_medida_nombre",
            "categoria_item",
            "finalidad_uso",
            "marca_preferida",
            "medida_especificacion",
            "equipo_destino",
            "reemplaza_malogrado",
            "perecible",
            "observacion",
            "tiene_foto",
            "estado",
            "version",
            "descripcion_reemplazo",
            "motivo_no_envio_nombre",
            "comentario_no_envio",
            "motivo_postergacion",
            "fecha_prevista",
            "fecha_hora_compra",
            "proveedor",
            "item_origen",
            "tipo_origen",
            "responsables",
            "motivo_anulacion",
            "fecha_anulacion",
            "anulado_por",
            "consultas",
        ]
        read_only_fields = fields

    def get_responsables(self, item) -> list[dict]:
        """Los vigentes: [{'id': 4, 'nombre': 'Luis Huamán'}]. Los retirados quedan en la base."""
        return [
            {"id": fila.usuario_asignado_id, "nombre": fila.usuario_asignado.nombre_completo}
            for fila in item.asignaciones.all()
            if fila.fecha_retiro is None
        ]

    def get_tiene_foto(self, item) -> bool:
        return bool(item.foto)

    def get_anulado_por(self, item) -> str | None:
        return _nombre(item.usuario_anulacion)


class PedidoResumenSerializer(serializers.ModelSerializer):
    """La fila de la W07: código, solicitante, tipo, fechas, ítems, lectura y estado."""

    solicitante = serializers.SerializerMethodField()
    es_propio = serializers.SerializerMethodField()
    cantidad_items = serializers.SerializerMethodField()
    resumen_items = serializers.SerializerMethodField()
    lectura = serializers.SerializerMethodField()
    consultas_pendientes = serializers.SerializerMethodField()

    class Meta:
        model = Pedido
        fields = [
            "id",
            "codigo",
            "tipo",
            "estado",
            "canal",
            "solicitante",
            "es_propio",
            "fecha_registro",
            "fecha_necesaria",
            "cantidad_items",
            "resumen_items",
            "lectura",
            "consultas_pendientes",
        ]
        read_only_fields = fields

    def get_consultas_pendientes(self, pedido) -> list[dict]:
        """Las preguntas de la oficina sin responder, para responderlas desde el inicio (W02)."""
        pendientes = []
        for item in pedido.items.all():
            for consulta in item.consultas.all():
                if consulta.respuesta is None and item.estado == PedidoItem.EN_CONSULTA:
                    pendientes.append(
                        {
                            "item_id": item.pk,
                            "item_descripcion": item.descripcion,
                            "version": item.version,
                            **ConsultaSerializer(consulta).data,
                        }
                    )
        return pendientes

    def get_solicitante(self, pedido) -> str:
        return pedido.usuario_solicitante.nombre_completo

    def get_es_propio(self, pedido) -> bool:
        usuario = self.context["request"].user
        return usuario.pk in (pedido.usuario_solicitante_id, pedido.usuario_registro_id)

    def get_cantidad_items(self, pedido) -> int:
        return len(pedido.items.all())

    def get_resumen_items(self, pedido) -> str:
        """'Manguera, Teflón y 2 más'."""
        descripciones = [item.descripcion for item in pedido.items.all()]
        resumen = ", ".join(descripciones[:ITEMS_EN_EL_RESUMEN])
        restantes = len(descripciones) - ITEMS_EN_EL_RESUMEN
        return f"{resumen} y {restantes} más" if restantes > 0 else resumen

    def get_lectura(self, pedido) -> dict | None:
        """La primera lectura: {'usuario': 'M. Vásquez', 'fecha_hora': …}."""
        lecturas = list(pedido.lecturas.all())
        if not lecturas:
            return None
        return {
            "usuario": _nombre_corto(lecturas[0].usuario),
            "nombre": lecturas[0].usuario.nombre_completo,
            "fecha_hora": serializers.DateTimeField().to_representation(lecturas[0].fecha_hora),
        }


def _numeros_de_las_lineas_que_salieron(item, pedido, numeros: dict) -> list[int]:
    """Los saldos de una división: las líneas hijas que no son una reposición."""
    saldos = []
    for otro in pedido.items.all():
        if otro.item_origen_id == item.pk and otro.tipo_origen != otro.REPOSICION:
            saldos.append(numeros[otro.pk])
    return saldos


def _numero_de_su_reposicion(item, pedido, numeros: dict) -> int | None:
    """HU06 CA3.2: el «N.º» de la línea que repone a esta."""
    for otro in pedido.items.all():
        if otro.item_origen_id == item.pk and otro.tipo_origen == otro.REPOSICION:
            return numeros[otro.pk]
    return None


class PedidoDetalleSerializer(PedidoResumenSerializer):
    items = serializers.SerializerMethodField()
    cargo_solicitante = serializers.CharField(
        source="usuario_solicitante.cargo", default=None, read_only=True
    )
    frente_area_nombre = serializers.CharField(
        source="frente_area.nombre", default=None, read_only=True
    )
    registrado_por = serializers.SerializerMethodField()
    anulado_por = serializers.SerializerMethodField()
    acciones = serializers.SerializerMethodField()
    lecturas = serializers.SerializerMethodField()

    class Meta(PedidoResumenSerializer.Meta):
        fields = PedidoResumenSerializer.Meta.fields + [
            "version",
            "cargo_solicitante",
            "registrado_por",
            "frente_area_nombre",
            "motivo_urgencia",
            "observacion",
            "motivo_anulacion",
            "fecha_anulacion",
            "anulado_por",
            "acciones",
            "lecturas",
            "items",
        ]
        read_only_fields = fields

    def get_items(self, pedido) -> list[dict]:
        """Numerados en el orden en que se pidieron, con lo que el usuario puede hacer."""
        usuario = self.context["request"].user
        numeros = {item.pk: numero for numero, item in enumerate(pedido.items.all(), start=1)}
        items = []
        for item in pedido.items.all():
            items.append(
                {
                    "numero": numeros[item.pk],
                    # CA4.2: el vínculo entre las líneas de una división, con sus «N.º».
                    "numero_origen": numeros.get(item.item_origen_id),
                    "numeros_derivados": _numeros_de_las_lineas_que_salieron(item, pedido, numeros),
                    "numero_reposicion": _numero_de_su_reposicion(item, pedido, numeros),
                    **ItemSerializer(item).data,
                    "acciones": acciones_del_item(item, pedido, usuario),
                }
            )
        return items

    def get_lecturas(self, pedido) -> list[dict]:
        """CA2.2: todas, de la primera a la última."""
        fecha = serializers.DateTimeField()
        return [
            {
                "usuario_id": lectura.usuario_id,
                "nombre": lectura.usuario.nombre_completo,
                "fecha_hora": fecha.to_representation(lectura.fecha_hora),
            }
            for lectura in pedido.lecturas.all()
        ]

    def get_registrado_por(self, pedido) -> str:
        return pedido.usuario_registro.nombre_completo

    def get_anulado_por(self, pedido) -> str | None:
        return _nombre(pedido.usuario_anulacion)

    def get_acciones(self, pedido) -> dict:
        return acciones_del_pedido(pedido, self.context["request"].user)


class EntradaDeLineaDeTiempoSerializer(serializers.Serializer):
    tipo = serializers.CharField()
    fecha_hora = serializers.DateTimeField()
    usuario_nombre = serializers.CharField(allow_null=True)
    estado = serializers.CharField(allow_null=True)
    evento = serializers.CharField(allow_null=True)
    comentario = serializers.CharField(allow_null=True)
    item_numero = serializers.IntegerField(allow_null=True)
    item_descripcion = serializers.CharField(allow_null=True)
