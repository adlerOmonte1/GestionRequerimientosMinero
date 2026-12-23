"""Filtros de las órdenes y los equipos (CU-07.8 CA8.2) y de la búsqueda (CU-09.3)."""

import django_filters
from django.db.models import Q

from apps.mantenimiento.models import Equipo, OrdenMantenimiento
from apps.mantenimiento.repositories import OrdenRepositorio
from common.filtros import FiltroSiNo

SITUACIONES = [("abiertas", "Abiertas"), ("cerradas", "Cerradas")]


class OrdenFilter(django_filters.FilterSet):
    situacion = django_filters.ChoiceFilter(choices=SITUACIONES, method="filtrar_por_situacion")
    estado = django_filters.ChoiceFilter(choices=OrdenMantenimiento.ESTADOS)
    tipo_equipo = django_filters.NumberFilter(field_name="equipo__tipo_equipo_id")
    codigo = django_filters.CharFilter(lookup_expr="icontains", label="Parte del código")
    desde = django_filters.DateFilter(field_name="fecha_reporte", lookup_expr="date__gte")
    hasta = django_filters.DateFilter(field_name="fecha_reporte", lookup_expr="date__lte")
    solicitante = django_filters.CharFilter(method="filtrar_por_solicitante")
    descripcion = django_filters.CharFilter(method="filtrar_por_descripcion")
    buscar = django_filters.CharFilter(method="filtrar_por_texto", label="Texto")

    class Meta:
        model = OrdenMantenimiento
        fields = []

    def filtrar_por_situacion(self, ordenes, nombre, situacion):
        cerradas = Q(estado__in=OrdenMantenimiento.ESTADOS_CERRADOS)
        if situacion == "cerradas":
            return ordenes.filter(cerradas)
        return ordenes.exclude(cerradas)

    def filtrar_por_solicitante(self, ordenes, nombre, texto):
        return OrdenRepositorio.reportadas_por(ordenes, texto)

    def filtrar_por_descripcion(self, ordenes, nombre, texto):
        return OrdenRepositorio.con_descripcion(ordenes, texto)

    def filtrar_por_texto(self, ordenes, nombre, texto):
        return OrdenRepositorio.buscar(ordenes, texto)


class EquipoFilter(django_filters.FilterSet):
    activo = FiltroSiNo()
    tipo_equipo = django_filters.NumberFilter()

    class Meta:
        model = Equipo
        fields = []
