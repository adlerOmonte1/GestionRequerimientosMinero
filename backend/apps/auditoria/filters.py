"""Filtros del listado de auditoría (CU-09.4 CA4.1): usuario, rango de fechas, tipo de operación,
entidad y texto. Las fechas se comparan en hora de Lima (CG7)."""

import django_filters

from apps.auditoria.repositories import EventoAuditoriaRepositorio
from common.eventos import Accion


class EventoAuditoriaFilter(django_filters.FilterSet):
    usuario = django_filters.NumberFilter(field_name="usuario_id", label="Id del usuario")
    accion = django_filters.ChoiceFilter(choices=Accion.OPCIONES, label="Tipo de operación")
    entidad = django_filters.CharFilter(label="Tabla afectada")
    desde = django_filters.DateFilter(field_name="fecha_hora", lookup_expr="date__gte")
    hasta = django_filters.DateFilter(field_name="fecha_hora", lookup_expr="date__lte")
    buscar = django_filters.CharFilter(method="filtrar_por_texto", label="Texto")

    def filtrar_por_texto(self, consulta, nombre_del_filtro, texto):
        return EventoAuditoriaRepositorio.buscar(consulta, texto)
