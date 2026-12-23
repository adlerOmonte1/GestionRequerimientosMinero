"""Consultas de lectura de catalogos. No escriben: guardar lo hacen los servicios.

Cada repositorio de catálogo ofrece dos vistas del mismo dato:
- `vigentes()` -> lo que se ofrece en los formularios (los activos).
- `todos()`    -> incluye los desactivados, para la pantalla del Administrador y para reactivarlos.

Los nombres se comparan con `Normalizar`, la misma función de los índices únicos del D07: así
«CAJA», «Cája» y «caja» son el mismo valor (CU-01.4 CA4.3).
"""

from django.db.models import Count, Max, Q, Value

from apps.catalogos.models import (
    CategoriaItem,
    Chofer,
    FrenteArea,
    ItemCatalogo,
    MotivoNoEnvio,
    Normalizar,
    ParametroSistema,
    TallerExterno,
    TipoEquipo,
    TipoVehiculo,
    UnidadMedida,
    Vehiculo,
)


class RepositorioCatalogo:
    modelo = None

    @classmethod
    def vigentes(cls):
        return cls.modelo.objects.filter(activo=True)

    @classmethod
    def todos(cls):
        return cls.modelo.objects.all()

    @classmethod
    def existe_nombre(cls, nombre, *, excluir_id=None):
        consulta = cls.modelo.objects.annotate(nombre_normalizado=Normalizar("nombre")).filter(
            nombre_normalizado=Normalizar(Value(nombre))
        )
        if excluir_id is not None:
            consulta = consulta.exclude(pk=excluir_id)
        return consulta.exists()

    @staticmethod
    def buscar(consulta, texto):
        """Los valores cuyo nombre contiene el texto, sin mayúsculas ni tildes ('CLÁVOS' encuentra
        'Clavos de 3 pulgadas')."""
        return consulta.annotate(nombre_normalizado=Normalizar("nombre")).filter(
            nombre_normalizado__contains=Normalizar(Value(texto))
        )


class UnidadMedidaRepositorio(RepositorioCatalogo):
    modelo = UnidadMedida


class CategoriaItemRepositorio(RepositorioCatalogo):
    modelo = CategoriaItem


class ItemCatalogoRepositorio(RepositorioCatalogo):
    modelo = ItemCatalogo

    @staticmethod
    def obtener_por_nombre(nombre):
        """El ítem que ya se llama así, escrito como sea; o None (CU-01.5 CA5.2)."""
        return (
            ItemCatalogo.objects.annotate(nombre_normalizado=Normalizar("nombre"))
            .filter(nombre_normalizado=Normalizar(Value(nombre)))
            .first()
        )


class MotivoNoEnvioRepositorio(RepositorioCatalogo):
    modelo = MotivoNoEnvio


class FrenteAreaRepositorio(RepositorioCatalogo):
    modelo = FrenteArea


class TipoEquipoRepositorio(RepositorioCatalogo):
    modelo = TipoEquipo


class TipoVehiculoRepositorio(RepositorioCatalogo):
    modelo = TipoVehiculo


class TallerExternoRepositorio(RepositorioCatalogo):
    modelo = TallerExterno


class ParametroRepositorio:
    @staticmethod
    def todos():
        return ParametroSistema.objects.order_by("clave")

    @staticmethod
    def obtener_por_clave(clave):
        """Siempre de la base, sin guardarlo en memoria: el valor nuevo rige desde la siguiente
        lectura (CU-01.6 CA6.1). Lanza DoesNotExist si la clave no existe."""
        return ParametroSistema.objects.get(clave=clave)


class VehiculoRepositorio(RepositorioCatalogo):
    modelo = Vehiculo

    @classmethod
    def vigentes(cls):
        return cls.todos().filter(activo=True)

    @classmethod
    def todos(cls):
        return Vehiculo.objects.select_related("tipo_vehiculo", "chofer_habitual")

    @staticmethod
    def con_sus_viajes(consulta):
        """W21: cuántos viajes hizo cada vehículo, cuándo fue el último y si está en camino. La
        relación la define `despachos`: se lee por su nombre, sin importarla (D08 §4.1)."""
        vigentes = ~Q(despachos__estado="ANULADO")
        return consulta.annotate(
            viajes=Count("despachos", filter=vigentes),
            ultimo_viaje=Max("despachos__fecha_hora_salida", filter=vigentes),
            viajes_en_camino=Count("despachos", filter=Q(despachos__estado="EN_TRANSITO")),
        )

    @staticmethod
    def existe_placa(placa):
        return Vehiculo.objects.filter(placa=placa).exists()


class ChoferRepositorio:
    @staticmethod
    def vigentes():
        return Chofer.objects.filter(activo=True)

    @staticmethod
    def existe_dni(dni):
        return Chofer.objects.filter(dni=dni).exists()
