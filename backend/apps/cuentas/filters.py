"""Filtros del listado de usuarios (W29): por perfil, por estado y por texto."""

import django_filters
from django.db.models import Q

from apps.cuentas.models import Usuario
from common.filtros import FiltroSiNo


class UsuarioFilter(django_filters.FilterSet):
    rol = django_filters.CharFilter(
        field_name="rol__nombre", help_text="UNIDAD_MINERA, OFICINA o ADMINISTRADOR"
    )
    is_active = FiltroSiNo()
    q = django_filters.CharFilter(
        method="buscar", help_text="Texto en el usuario, los nombres o los apellidos"
    )

    class Meta:
        model = Usuario
        fields = ["rol", "is_active", "q"]

    def buscar(self, consulta, nombre, texto):
        return consulta.filter(
            Q(username__icontains=texto)
            | Q(nombres__icontains=texto)
            | Q(apellidos__icontains=texto)
        )
