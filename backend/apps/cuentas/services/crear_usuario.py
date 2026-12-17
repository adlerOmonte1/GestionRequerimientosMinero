"""CrearUsuario · HU01 · CU-01.2 · RF03 · CA2.1, CA2.2.

El Administrador no elige la contraseña: el sistema genera una temporal que se muestra una sola
vez y el usuario debe cambiar al ingresar (RF04, CA3.4).
"""

from dataclasses import dataclass

from apps.cuentas.domain.clave_temporal import generar_clave_temporal
from apps.cuentas.domain.reglas_de_usuario import normalizar_username, validar_username
from apps.cuentas.models import Rol
from apps.cuentas.repositories import RolRepositorio, UsuarioRepositorio
from core.casos_de_uso import CasoDeUso
from core.errores import ValidacionNegocio
from core.eventos import EventoDominio

from .resultados import ResultadoConClaveTemporal


@dataclass(frozen=True)
class DatosNuevoUsuario:
    username: str
    nombres: str
    apellidos: str
    rol: str  # UNIDAD_MINERA, OFICINA o ADMINISTRADOR
    cargo: str = ""


class CrearUsuario(CasoDeUso):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.usuarios = UsuarioRepositorio()
        self.roles = RolRepositorio()

    def validar(self) -> None:
        if not self.datos.nombres.strip():
            raise ValidacionNegocio("Ingrese los nombres.", campo="nombres")
        if not self.datos.apellidos.strip():
            raise ValidacionNegocio("Ingrese los apellidos.", campo="apellidos")
        validar_username(normalizar_username(self.datos.username))
        if self.datos.rol not in Rol.Nombre.values:
            raise ValidacionNegocio("El perfil indicado no existe.", campo="rol")

    def aplicar(self) -> ResultadoConClaveTemporal:
        username = normalizar_username(self.datos.username)
        if self.usuarios.existe_username(username):
            raise ValidacionNegocio("El nombre de usuario ya está registrado.", campo="username")
        clave_temporal = generar_clave_temporal()
        usuario = self.usuarios.crear(
            username,
            clave_temporal,
            self.datos.nombres.strip(),
            self.datos.apellidos.strip(),
            self.roles.por_nombre(self.datos.rol),
            self.datos.cargo.strip(),
        )
        usuario.debe_cambiar_clave = True
        self.usuarios.guardar(usuario)
        return ResultadoConClaveTemporal(usuario, clave_temporal)

    def eventos(self, resultado: ResultadoConClaveTemporal) -> list[EventoDominio]:
        usuario = resultado.usuario
        return [
            EventoDominio(
                nombre="UsuarioCreado",
                accion="CREAR",
                entidad="usuario",
                entidad_id=usuario.pk,
                usuario_id=self.actor.pk,
                valores_nuevos={
                    "username": usuario.username,
                    "nombres": usuario.nombres,
                    "apellidos": usuario.apellidos,
                    "rol": usuario.rol.nombre,
                    "cargo": usuario.cargo,
                    "is_active": True,
                },
                direccion_ip=self.direccion_ip,
            )
        ]
