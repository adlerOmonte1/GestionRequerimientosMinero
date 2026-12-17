"""DesactivarUsuario · CU-01.2 · RF03 · CA2.3 a CA2.5. Baja lógica: nunca se borra (RN19)."""

from apps.cuentas.domain.reglas_de_usuario import exigir_otro_administrador
from apps.cuentas.models import Rol, Usuario
from apps.cuentas.repositories import UsuarioRepositorio
from core.casos_de_uso import CasoDeUso
from core.errores import ValidacionNegocio
from core.eventos import EventoDominio


class DesactivarUsuario(CasoDeUso):
    """`datos` es el id del usuario que se desactiva."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.usuarios = UsuarioRepositorio()

    def aplicar(self) -> Usuario:
        usuario = self.usuarios.bloquear(self.datos)
        if not usuario.is_active:
            raise ValidacionNegocio("El usuario ya está desactivado.")
        if usuario.rol.nombre == Rol.Nombre.ADMINISTRADOR:
            exigir_otro_administrador(
                self.usuarios.contar_administradores_activos(excluyendo_id=usuario.pk)
            )
        usuario.is_active = False
        return self.usuarios.guardar(usuario)

    def eventos(self, resultado: Usuario) -> list[EventoDominio]:
        return [
            EventoDominio(
                nombre="UsuarioDesactivado",
                accion="DESACTIVAR",
                entidad="usuario",
                entidad_id=resultado.pk,
                usuario_id=self.actor.pk,
                valores_anteriores={"is_active": True},
                valores_nuevos={"is_active": False},
                direccion_ip=self.direccion_ip,
            )
        ]
