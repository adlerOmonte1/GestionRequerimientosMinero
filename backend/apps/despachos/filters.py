"""Filtros de los despachos (W15, W19 y la búsqueda del CU-09.3) y de los viajes de un vehículo
(CU-05.4 CA4.2)."""

import django_filters

from apps.catalogos.services.validadores import normalizar_placa
from apps.despachos.models import Despacho
from apps.despachos.repositories import DespachoRepositorio


class DespachoFilter(django_filters.FilterSet):
    estado = django_filters.ChoiceFilter(choices=Despacho.ESTADOS)
    sentido = django_filters.ChoiceFilter(choices=Despacho.SENTIDOS)
    codigo = django_filters.CharFilter(lookup_expr="icontains", label="Parte del código")
    desde = django_filters.DateFilter(field_name="fecha_hora_salida", lookup_expr="date__gte")
    hasta = django_filters.DateFilter(field_name="fecha_hora_salida", lookup_expr="date__lte")
    vehiculo = django_filters.CharFilter(method="filtrar_por_vehiculo", label="Parte de la placa")
    descripcion = django_filters.CharFilter(method="filtrar_por_descripcion")
    buscar = django_filters.CharFilter(method="filtrar_por_texto", label="Texto")

    def filtrar_por_vehiculo(self, consulta, nombre_del_filtro, placa):
        return consulta.filter(vehiculo__placa__contains=normalizar_placa(placa))

    def filtrar_por_descripcion(self, consulta, nombre_del_filtro, texto):
        return DespachoRepositorio.con_descripcion(consulta, texto)

    def filtrar_por_texto(self, consulta, nombre_del_filtro, texto):
        return DespachoRepositorio.buscar(consulta, texto, normalizar_placa(texto))


class ViajeFilter(django_filters.FilterSet):
    """Por el día de la salida, en hora de Lima (CG7)."""

    desde = django_filters.DateFilter(field_name="fecha_hora_salida", lookup_expr="date__gte")
    hasta = django_filters.DateFilter(field_name="fecha_hora_salida", lookup_expr="date__lte")
