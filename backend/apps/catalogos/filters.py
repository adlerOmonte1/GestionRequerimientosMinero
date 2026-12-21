"""Filtros de los listados de catalogos. `?buscar=` es la búsqueda de sugerencias de ítems
(CU-01.5): ignora mayúsculas y tildes."""

import django_filters

from apps.catalogos.models import Vehiculo
from apps.catalogos.repositories import RepositorioCatalogo
from apps.catalogos.services.validadores import normalizar_placa


class CatalogoFilter(django_filters.FilterSet):
    """Sirve a los ocho catálogos: filtra el listado que le entrega la vista."""

    buscar = django_filters.CharFilter(method="filtrar_por_nombre", label="Parte del nombre")

    def filtrar_por_nombre(self, consulta, nombre_del_filtro, texto):
        return RepositorioCatalogo.buscar(consulta, texto)


class VehiculoFilter(django_filters.FilterSet):
    titularidad = django_filters.ChoiceFilter(choices=Vehiculo.TITULARIDADES)
    placa = django_filters.CharFilter(method="filtrar_por_placa", label="Parte de la placa")

    class Meta:
        model = Vehiculo
        fields = ["titularidad", "placa"]

    def filtrar_por_placa(self, consulta, nombre_del_filtro, texto):
        return consulta.filter(placa__contains=normalizar_placa(texto))
