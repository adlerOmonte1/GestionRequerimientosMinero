"""Consultas de equipos y órdenes. No guardan: guardar lo hacen los servicios."""

from django.db.models import Case, IntegerField, Prefetch, Q, Value, When

from apps.catalogos.models import Normalizar
from apps.mantenimiento.models import Equipo, HistorialEstadoOrden, OrdenMantenimiento


def _historial_en_orden():
    entradas = HistorialEstadoOrden.objects.order_by("fecha_hora", "id")
    return entradas.select_related("usuario", "usuario_responsable", "taller_externo")


class EquipoRepositorio:
    @staticmethod
    def todos():
        ordenes_abiertas = OrdenMantenimiento.objects.exclude(
            estado__in=OrdenMantenimiento.ESTADOS_CERRADOS
        )
        return Equipo.objects.select_related("tipo_equipo").prefetch_related(
            Prefetch("ordenes", queryset=ordenes_abiertas, to_attr="ordenes_abiertas")
        )

    @staticmethod
    def bloquear(equipo_id: int) -> Equipo:
        return Equipo.objects.select_for_update().get(pk=equipo_id)

    @staticmethod
    def existe_codigo_interno(codigo: str) -> bool:
        """Con la misma comparación del índice del D07: 'bom-01' ya existe si hay 'BOM-01'."""
        iguales = Equipo.objects.alias(limpio=Normalizar("codigo_interno"))
        return iguales.filter(limpio=Normalizar(Value(codigo))).exists()

    @staticmethod
    def existe_numero_serie(numero: str) -> bool:
        iguales = Equipo.objects.alias(limpio=Normalizar("numero_serie"))
        return iguales.filter(limpio=Normalizar(Value(numero))).exists()


class OrdenRepositorio:
    @staticmethod
    def todas():
        """CA1.4: primero las abiertas y, entre ellas, las que detienen la operación."""
        abiertas_primero = Case(
            When(estado__in=OrdenMantenimiento.ESTADOS_CERRADOS, then=Value(1)),
            default=Value(0),
            output_field=IntegerField(),
        )
        ordenes = OrdenMantenimiento.objects.select_related(
            "equipo__tipo_equipo", "taller_externo", "usuario_reporta"
        )
        ordenes = ordenes.prefetch_related(Prefetch("historial", queryset=_historial_en_orden()))
        return ordenes.order_by(abiertas_primero, "-detiene_operacion", "-fecha_reporte", "-id")

    @staticmethod
    def con_descripcion(ordenes, texto: str):
        """Por la falla observada, sin mayúsculas ni tildes (CU-09.3 CA3.2)."""
        normalizadas = ordenes.annotate(falla_normalizada=Normalizar("falla_observada"))
        return normalizadas.filter(falla_normalizada__contains=Normalizar(Value(texto)))

    @staticmethod
    def buscar(ordenes, texto: str):
        """Por código, falla o equipo (W26)."""
        por_falla = OrdenRepositorio.con_descripcion(OrdenMantenimiento.objects.all(), texto)
        return ordenes.filter(
            Q(codigo__icontains=texto)
            | Q(pk__in=por_falla.values("pk"))
            | Q(equipo__tipo_equipo__nombre__icontains=texto)
            | Q(equipo__marca__icontains=texto)
            | Q(equipo__modelo__icontains=texto)
            | Q(equipo__codigo_interno__icontains=texto)
            | Q(equipo__numero_serie__icontains=texto)
        )

    @staticmethod
    def reportadas_por(ordenes, texto: str):
        normalizadas = ordenes.annotate(
            nombres_normalizados=Normalizar("usuario_reporta__nombres"),
            apellidos_normalizados=Normalizar("usuario_reporta__apellidos"),
        )
        return normalizadas.filter(
            Q(nombres_normalizados__contains=Normalizar(Value(texto)))
            | Q(apellidos_normalizados__contains=Normalizar(Value(texto)))
        )

    @staticmethod
    def abiertas():
        return OrdenRepositorio.todas().exclude(estado__in=OrdenMantenimiento.ESTADOS_CERRADOS)

    @staticmethod
    def del_equipo(equipo_id: int):
        """CA8.3: de la más reciente a la más antigua."""
        ordenes = OrdenRepositorio.todas().filter(equipo_id=equipo_id)
        return ordenes.order_by("-fecha_reporte", "-id")

    @staticmethod
    def abierta_del_equipo(equipo_id: int) -> OrdenMantenimiento | None:
        ordenes = OrdenMantenimiento.objects.filter(equipo_id=equipo_id)
        return ordenes.exclude(estado__in=OrdenMantenimiento.ESTADOS_CERRADOS).first()

    @staticmethod
    def bloquear(orden_id: int) -> OrdenMantenimiento:
        return OrdenMantenimiento.objects.select_for_update().get(pk=orden_id)

    @staticmethod
    def ids_de_implicados(orden: OrdenMantenimiento) -> list[int]:
        """Quien reportó y todos los que registraron o tuvieron a cargo alguna etapa: [3, 5]."""
        implicados = {orden.usuario_reporta_id}
        entradas = HistorialEstadoOrden.objects.filter(orden_mantenimiento_id=orden.pk)
        for usuario_id, responsable_id in entradas.values_list(
            "usuario_id", "usuario_responsable_id"
        ):
            implicados.add(usuario_id)
            implicados.add(responsable_id)
        implicados.discard(None)
        return sorted(implicados)
