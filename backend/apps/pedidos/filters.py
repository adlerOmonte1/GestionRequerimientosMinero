"""Filtros de la W07 y de la búsqueda (CU-09.3): todos los que llegan deben cumplirse (CA3.1)."""

import django_filters

from apps.catalogos.services.validadores import normalizar_placa
from apps.pedidos.models import Pedido
from apps.pedidos.repositories import PedidoRepositorio
from common.filtros import FiltroSiNo


class PedidoFilter(django_filters.FilterSet):
    mios = FiltroSiNo(method="filtrar_propios", label="Solo los propios")
    estado = django_filters.ChoiceFilter(choices=Pedido.ESTADOS)
    tipo = django_filters.ChoiceFilter(choices=Pedido.TIPOS)
    buscar = django_filters.CharFilter(method="filtrar_por_texto", label="Texto")
    codigo = django_filters.CharFilter(lookup_expr="icontains", label="Parte del código")
    desde = django_filters.DateFilter(field_name="fecha_registro", lookup_expr="date__gte")
    hasta = django_filters.DateFilter(field_name="fecha_registro", lookup_expr="date__lte")
    solicitante = django_filters.CharFilter(method="filtrar_por_solicitante")
    descripcion = django_filters.CharFilter(method="filtrar_por_descripcion")
    vehiculo = django_filters.CharFilter(method="filtrar_por_vehiculo", label="Parte de la placa")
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

    def filtrar_por_solicitante(self, consulta, nombre_del_filtro, texto):
        return PedidoRepositorio.del_solicitante(consulta, texto)

    def filtrar_por_descripcion(self, consulta, nombre_del_filtro, texto):
        return PedidoRepositorio.con_descripcion(consulta, texto)

    def filtrar_por_vehiculo(self, consulta, nombre_del_filtro, placa):
        return PedidoRepositorio.que_salieron_en(consulta, normalizar_placa(placa))
