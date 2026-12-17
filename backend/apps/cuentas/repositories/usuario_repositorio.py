"""Consultas de usuarios y perfiles. Ninguna otra capa toca `Usuario.objects` directamente."""

from django.db.models import QuerySet

from apps.cuentas.models import Rol, Usuario
from core.repositorios import RepositorioBase


class UsuarioRepositorio(RepositorioBase[Usuario]):
    modelo = Usuario

    def consulta(self) -> QuerySet[Usuario]:
        return Usuario.objects.select_related("rol")

    def listar(self) -> QuerySet[Usuario]:
        return self.consulta().order_by("username")

    def existe_username(self, username: str) -> bool:
        return Usuario.objects.filter(username=username).exists()

    def bloquear_por_username(self, username: str) -> Usuario | None:
        """Lee al usuario bloqueándolo, para que dos intentos simultáneos no se salten el conteo."""
        return self.consulta().select_for_update(of=("self",)).filter(username=username).first()

    def contar_administradores_activos(self, excluyendo_id: int | None = None) -> int:
        activos = Usuario.objects.filter(rol__nombre=Rol.Nombre.ADMINISTRADOR, is_active=True)
        if excluyendo_id is not None:
            activos = activos.exclude(pk=excluyendo_id)
        return activos.count()

    def crear(self, username, clave, nombres, apellidos, rol, cargo) -> Usuario:
        return Usuario.objects.create_user(
            username, clave, nombres, apellidos, rol, cargo=cargo or None
        )


class RolRepositorio:
    def por_nombre(self, nombre: str) -> Rol | None:
        return Rol.objects.filter(nombre=nombre).first()
