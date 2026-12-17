"""CambiarClave · HU01 · CU-01.3 · RF04, RNF10. Obligatorio tras un restablecimiento (CA3.4)."""

from dataclasses import dataclass

from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError

from apps.cuentas.models import Usuario
from apps.cuentas.repositories import UsuarioRepositorio
from core.casos_de_uso import CasoDeUso
from core.errores import ValidacionNegocio
from core.eventos import EventoDominio


@dataclass(frozen=True)
class DatosCambioClave:
    clave_actual: str
    clave_nueva: str


class CambiarClave(CasoDeUso):
    """El usuario cambia su propia contraseña. Devuelve el usuario actualizado."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.usuarios = UsuarioRepositorio()

    def validar(self) -> None:
        if not self.datos.clave_actual:
            raise ValidacionNegocio("Ingrese su contraseña actual.", campo="clave_actual")
        if not self.datos.clave_nueva:
            raise ValidacionNegocio("Ingrese la contraseña nueva.", campo="clave_nueva")

    def aplicar(self) -> Usuario:
        usuario = self.usuarios.bloquear(self.actor.pk)
        if not usuario.check_password(self.datos.clave_actual):
            raise ValidacionNegocio("La contraseña actual no es correcta.", campo="clave_actual")
        if self.datos.clave_actual == self.datos.clave_nueva:
            raise ValidacionNegocio(
                "La contraseña nueva debe ser distinta de la actual.", campo="clave_nueva"
            )
        try:
            validate_password(
                self.datos.clave_nueva, usuario
            )  # política de longitud y de claves comunes (RNF10)
        except ValidationError as error:
            raise ValidacionNegocio(" ".join(error.messages), campo="clave_nueva") from error
        usuario.set_password(self.datos.clave_nueva)
        usuario.debe_cambiar_clave = False
        return self.usuarios.guardar(usuario)

    def eventos(self, resultado: Usuario) -> list[EventoDominio]:
        return [
            EventoDominio(
                nombre="ClaveCambiada",
                accion="MODIFICAR",
                entidad="usuario",
                entidad_id=resultado.pk,
                usuario_id=resultado.pk,
                valores_nuevos={"debe_cambiar_clave": False},  # nunca el valor de la contraseña
                direccion_ip=self.direccion_ip,
            )
        ]
