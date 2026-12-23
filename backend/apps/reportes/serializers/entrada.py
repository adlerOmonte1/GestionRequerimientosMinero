"""Lo que llega en la consulta de los reportes."""

from rest_framework import serializers


class PeriodoSerializer(serializers.Serializer):
    """`?desde=2026-12-01&hasta=2026-12-31`; sin una fecha, ese extremo queda abierto."""

    desde = serializers.DateField(required=False, allow_null=True, default=None)
    hasta = serializers.DateField(required=False, allow_null=True, default=None)
