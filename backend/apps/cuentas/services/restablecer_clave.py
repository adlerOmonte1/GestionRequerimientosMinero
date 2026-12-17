"""RestablecerClavePorAdministrador · HU01 · CU-01.3 · RF04 · CA3.4. Sin correo (ADR-18)."""

from apps.cuentas.domain.clave_temporal import generar_clave_temporal
from apps.cuentas.repositories import UsuarioRepositorio
from core.casos_de_uso import CasoDeUso
from core.eventos import EventoDominio

from .resultados import ResultadoConClaveTemporal


class RestablecerClavePorAdministrador(CasoDeUso):
    """`datos` es el id del usuario.

    También lo desbloquea: intentos en cero y sin fecha de bloqueo.
    """

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.usuarios = UsuarioRepositorio()

    def aplicar(self) -> ResultadoConClaveTemporal:
        usuario = self.usuarios.bloquear(self.datos)
        clave_temporal = generar_clave_temporal()
        usuario.set_password(
            clave_temporal
        )  # cifrada; cierra además las sesiones abiertas del usuario
        usuario.debe_cambiar_clave = True
        usuario.intentos_fallidos = 0
        usuario.bloqueado_hasta = None
        self.usuarios.guardar(usuario)
        return ResultadoConClaveTemporal(usuario, clave_temporal)

    def eventos(self, resultado: ResultadoConClaveTemporal) -> list[EventoDominio]:
        return [
            EventoDominio(
                nombre="ClaveRestablecida",
                accion="MODIFICAR",
                entidad="usuario",
                entidad_id=resultado.usuario.pk,
                usuario_id=self.actor.pk,
                valores_nuevos={"debe_cambiar_clave": True},  # nunca la clave, ni cifrada
                direccion_ip=self.direccion_ip,
            )
        ]
