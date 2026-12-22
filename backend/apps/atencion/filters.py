"""Filtros del listado de ítems atendidos (W12, W13 y el inicio de la oficina)."""

import django_filters

from apps.atencion.repositories import ItemsAtendidosRepositorio
from apps.pedidos.models import PedidoItem
from common.filtros import FiltroSiNo


class ItemAtendidoFilter(django_filters.FilterSet):
    estado = django_filters.ChoiceFilter(choices=PedidoItem.ESTADOS)
    mis_encargos = FiltroSiNo(method="filtrar_mis_encargos", label="Lo que me asignaron")

    def filtrar_mis_encargos(self, consulta, nombre_del_filtro, solo_mios):
        if not solo_mios:
            return consulta
        return ItemsAtendidosRepositorio.encargados_a(consulta, self.request.user)
