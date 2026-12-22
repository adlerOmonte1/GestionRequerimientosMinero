"""Filtros de la bandeja (CU-08.2)."""

import django_filters


class NotificacionFilter(django_filters.FilterSet):
    # `?leida=false` da también el contador del menú: su `count` (CA2.1)
    leida = django_filters.BooleanFilter(
        field_name="fecha_lectura", lookup_expr="isnull", exclude=True, label="Leída"
    )
