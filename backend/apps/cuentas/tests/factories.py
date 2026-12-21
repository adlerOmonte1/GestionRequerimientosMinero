import factory

from apps.cuentas.models import Rol, Usuario

CLAVE = "Clave-segura-123"


class RolFactory(factory.django.DjangoModelFactory):
    """Los tres perfiles ya los carga la migración de datos: la fábrica los reutiliza."""

    class Meta:
        model = Rol
        django_get_or_create = ("nombre",)

    nombre = Rol.OFICINA


class UsuarioFactory(factory.django.DjangoModelFactory):
    class Meta:
        model = Usuario
        django_get_or_create = ("username",)

    username = factory.Sequence(lambda n: f"usuario{n}")
    nombres = "Nombre"
    apellidos = "Apellido"
    rol = factory.SubFactory(RolFactory)
    password = factory.django.Password(CLAVE)  # cifrada, como la guarda Django
