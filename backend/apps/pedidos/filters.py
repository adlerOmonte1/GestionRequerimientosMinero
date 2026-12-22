"""Filtros de la W07: propios (CA8.1), estado, tipo y texto (código, solicitante o ítem)."""

import django_filters

from apps.pedidos.models import Pedido
from apps.pedidos.repositories import PedidoRepositorio
from common.filtros import FiltroSiNo


class PedidoFilter(django_filters.FilterSet):
    mios = FiltroSiNo(method="filtrar_propios", label="Solo los propios")
    estado = django_filters.ChoiceFilter(choices=Pedido.ESTADOS)
    tipo = django_filters.ChoiceFilter(choices=Pedido.TIPOS)
    buscar = django_filters.CharFilter(method="filtrar_por_texto", label="Texto")
    en_curso = FiltroSiNo(method="filtrar_en_curso", label="Ni cerrados ni anulados")
    con_consulta = FiltroSiNo(method="filtrar_con_consulta", label="Con una consulta sin responder")

    def filtrar_propios(self, consulta, nombre_del_filtro, solo_propios):
        if not solo_propios:
            return consulta
        return PedidoRepositorio.propios(consulta, self.request.user)

    def filtrar_en_curso(self, consulta, nombre_del_filtro, solo_en_curso):
        if not solo_en_curso:
            return consulta
        return consulta.exclude(estado__in=[Pedido.CERRADO, Pedido.ANULADO])

    def filtrar_con_consulta(self, consulta, nombre_del_filtro, solo_con_consulta):
        if not solo_con_consulta:
            return consulta
        return PedidoRepositorio.con_consulta_abierta(consulta)

    def filtrar_por_texto(self, consulta, nombre_del_filtro, texto):
        return PedidoRepositorio.buscar(consulta, texto)
