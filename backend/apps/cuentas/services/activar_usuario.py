"""ActivarUsuario · HU01 · CU-01.2 · RF03. Deshace una desactivación."""

from apps.cuentas.models import Usuario
from apps.cuentas.repositories import UsuarioRepositorio
from core.casos_de_uso import CasoDeUso
from core.errores import ValidacionNegocio
from core.eventos import EventoDominio


class ActivarUsuario(CasoDeUso):
    """`datos` es el id del usuario que se activa."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.usuarios = UsuarioRepositorio()

    def aplicar(self) -> Usuario:
        usuario = self.usuarios.bloquear(self.datos)
        if usuario.is_active:
            raise ValidacionNegocio("El usuario ya está activo.")
        usuario.is_active = True
        return self.usuarios.guardar(usuario)

    def eventos(self, resultado: Usuario) -> list[EventoDominio]:
        return [
            EventoDominio(
                nombre="UsuarioActivado",
                accion="MODIFICAR",
                entidad="usuario",
                entidad_id=resultado.pk,
                usuario_id=self.actor.pk,
                valores_anteriores={"is_active": False},
                valores_nuevos={"is_active": True},
                direccion_ip=self.direccion_ip,
            )
        ]
