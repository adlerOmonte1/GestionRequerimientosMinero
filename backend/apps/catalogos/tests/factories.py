import factory

from apps.catalogos.models import Chofer, ItemCatalogo, TallerExterno, TipoVehiculo, Vehiculo


class TipoVehiculoFactory(factory.django.DjangoModelFactory):
    """Los cuatro tipos iniciales ya los carga la migración de datos: se reutilizan por nombre."""

    class Meta:
        model = TipoVehiculo
        django_get_or_create = ("nombre",)

    nombre = "Camioneta"
    clase = TipoVehiculo.MENOR


class ChoferFactory(factory.django.DjangoModelFactory):
    class Meta:
        model = Chofer

    nombres = "Luis"
    apellidos = factory.Sequence(lambda n: f"Quispe {n}")


class VehiculoFactory(factory.django.DjangoModelFactory):
    class Meta:
        model = Vehiculo
        django_get_or_create = ("placa",)

    placa = factory.Sequence(lambda n: f"ABC{n:03d}")
    tipo_vehiculo = factory.SubFactory(TipoVehiculoFactory)
    titularidad = Vehiculo.PROPIO
    chofer_habitual = factory.SubFactory(ChoferFactory)


class ItemCatalogoFactory(factory.django.DjangoModelFactory):
    class Meta:
        model = ItemCatalogo

    nombre = factory.Sequence(lambda n: f"Ítem {n}")


class TallerExternoFactory(factory.django.DjangoModelFactory):
    class Meta:
        model = TallerExterno

    nombre = factory.Sequence(lambda n: f"Taller {n}")
