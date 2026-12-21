"""Consultas de usuarios y perfiles. Ninguna otra capa toca `Usuario.objects` directamente."""

from django.db.models import QuerySet

from apps.cuentas.models import Rol, Usuario


class UsuarioRepositorio:
    @staticmethod
    def listar() -> QuerySet[Usuario]:
        return Usuario.objects.select_related("rol").order_by("username")

    @staticmethod
    def bloquear(usuario_id: int) -> Usuario:
        """Lee al usuario bloqueando su fila hasta que termine la transacción, para que dos
        operaciones simultáneas no se pisen. Lanza DoesNotExist (404) si no existe."""
        consulta = Usuario.objects.select_related("rol").select_for_update(of=("self",))
        return consulta.get(pk=usuario_id)

    @staticmethod
    def bloquear_por_username(username: str) -> Usuario | None:
        """Igual que `bloquear`, pero por nombre de usuario; None si no existe.

        Ejemplo: dos intentos de ingreso a la vez no se saltan el conteo de fallos.
        """
        consulta = Usuario.objects.select_related("rol").select_for_update(of=("self",))
        return consulta.filter(username=username).first()

    @staticmethod
    def hay_usuario_con_username(username: str) -> bool:
        return Usuario.objects.filter(username=username).exists()

    @staticmethod
    def contar_administradores_activos(excluyendo_id: int | None = None) -> int:
        """Ejemplo: con 2 administradores activos, contar(excluyendo_id=7) → 1 si el 7 es uno."""
        activos = Usuario.objects.filter(rol__nombre=Rol.Nombre.ADMINISTRADOR, is_active=True)
        if excluyendo_id is not None:
            activos = activos.exclude(pk=excluyendo_id)
        return activos.count()

    @staticmethod
    def crear_usuario(username, clave, nombres, apellidos, rol, cargo) -> Usuario:
        """La contraseña se guarda cifrada (RNF10); un cargo vacío se guarda como nulo.

        Todo usuario nuevo nace con clave temporal: debe cambiarla al ingresar (CA3.4).
        """
        return Usuario.objects.create_user(
            username,
            clave,
            nombres,
            apellidos,
            rol,
            cargo=cargo or None,
            debe_cambiar_clave=True,
        )

    @staticmethod
    def guardar(usuario: Usuario) -> Usuario:
        usuario.save()
        return usuario


class RolRepositorio:
    @staticmethod
    def buscar_rol_por_nombre(nombre: str) -> Rol | None:
        """Ejemplo: buscar_rol_por_nombre('OFICINA') → el perfil Oficina; uno inexistente → None."""
        return Rol.objects.filter(nombre=nombre).first()
