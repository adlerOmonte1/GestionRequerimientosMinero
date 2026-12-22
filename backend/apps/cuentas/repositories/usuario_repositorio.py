"""Consultas de lectura sobre usuarios y perfiles. No escriben: guardar lo hacen los servicios."""

from apps.cuentas.models import Rol, Usuario


class UsuarioRepositorio:
    @staticmethod
    def listar_todos():
        """Activos e inactivos: el Administrador los ve todos para poder reactivarlos (W29)."""
        return Usuario.objects.select_related("rol").order_by("username")

    @staticmethod
    def listar_activos():
        """Para elegir responsables o solicitante: los desactivados no se ofrecen (HU04 CA2.4)."""
        return (
            Usuario.objects.select_related("rol")
            .filter(is_active=True)
            .order_by("nombres", "apellidos")
        )

    @staticmethod
    def obtener_por_username(username):
        return Usuario.objects.select_related("rol").filter(username=username).first()

    @staticmethod
    def obtener_por_username_para_actualizar(username):
        """Bloquea la fila hasta que termine la transacción: dos intentos de ingreso a la vez no se
        saltan el conteo de fallos (CU-01.1 CA1.3)."""
        consulta = Usuario.objects.select_related("rol").select_for_update(of=("self",))
        return consulta.filter(username=username).first()

    @staticmethod
    def existe_username(username, *, excluir_id=None):
        consulta = Usuario.objects.filter(username=username)
        if excluir_id is not None:
            consulta = consulta.exclude(pk=excluir_id)
        return consulta.exists()

    @staticmethod
    def contar_administradores_activos(*, excluir_id=None):
        consulta = Usuario.objects.filter(rol__nombre=Rol.ADMINISTRADOR, is_active=True)
        if excluir_id is not None:
            consulta = consulta.exclude(pk=excluir_id)
        return consulta.count()


class RolRepositorio:
    @staticmethod
    def obtener_por_nombre(nombre):
        return Rol.objects.filter(nombre=nombre).first()
