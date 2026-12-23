"""Lo que devuelven los reportes. Los tiempos van en segundos y los porcentajes de 0 a 100; `null`
es «sin datos» (CA2.2)."""

from rest_framework import serializers


class IndicadorSerializer(serializers.Serializer):
    codigo = serializers.CharField()
    unidad = serializers.ChoiceField(choices=["duracion", "porcentaje"])
    valor = serializers.FloatField(allow_null=True)
    numerador = serializers.IntegerField()
    denominador = serializers.IntegerField(allow_null=True)


class PedidosPorEstadoSerializer(serializers.Serializer):
    estado = serializers.CharField()
    cantidad = serializers.IntegerField()


class PedidosPorTipoSerializer(serializers.Serializer):
    tipo = serializers.CharField()
    pedidos = serializers.IntegerField()
    lectura = serializers.IntegerField(allow_null=True)
    atencion = serializers.IntegerField(allow_null=True)
    faltantes = serializers.FloatField(allow_null=True)


class TiempoPorEtapaSerializer(serializers.Serializer):
    etapa = serializers.CharField()
    duracion = serializers.IntegerField(allow_null=True)


class IndicadoresSerializer(serializers.Serializer):
    desde = serializers.DateField(allow_null=True)
    hasta = serializers.DateField(allow_null=True)
    pedidos_enviados = serializers.IntegerField()
    indicadores = IndicadorSerializer(many=True)
    pedidos_por_estado = PedidosPorEstadoSerializer(many=True)
    pedidos_por_tipo = PedidosPorTipoSerializer(many=True)
    mantenimiento_por_etapa = TiempoPorEtapaSerializer(many=True)


class ColumnaSerializer(serializers.Serializer):
    clave = serializers.CharField()
    titulo = serializers.CharField()
    tipo = serializers.CharField()


class ReporteSerializer(serializers.Serializer):
    titulo = serializers.CharField()
    columnas = ColumnaSerializer(many=True)
    filas = serializers.ListField(child=serializers.DictField())
    totales = serializers.DictField(allow_null=True)
