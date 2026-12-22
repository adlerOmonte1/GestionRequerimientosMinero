"""Piezas de filtro comunes a las apps."""

import django_filters


class FiltroSiNo(django_filters.BooleanFilter):
    """`?activo=1` o `?activo=true`: la aplicación manda `1` y `0`, y el filtro de la biblioteca,
    declarado a mano, ignora esos valores sin avisar."""

    def __init__(self, *args, **kwargs):
        kwargs.setdefault("widget", django_filters.widgets.BooleanWidget())
        super().__init__(*args, **kwargs)
