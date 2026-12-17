"""IniciarSesion · HU01 · CU-01.1 · RF01, RF02 · RNF22.

Secuencia: docs/modulos/M01-acceso-usuarios-catalogos/diagramas/secuencia/CU-01.1-*.md
"""

from dataclasses import dataclass

from apps.cuentas.domain.politica_de_bloqueo import PoliticaDeBloqueo
from apps.cuentas.domain.reglas_de_usuario import normalizar_username
from apps.cuentas.models import Usuario
from apps.cuentas.repositories import UsuarioRepositorio
from core.casos_de_uso import CasoDeUso
from core.errores import ValidacionNegocio
from core.eventos import EventoDominio

MENSAJE_GENERICO = (
    "Usuario o contraseña incorrectos."  # no revela cuál de los dos datos falló (CA1.2)
)
MENSAJE_BLOQUEADA = (
    "Su cuenta está bloqueada temporalmente por intentos fallidos. "
    "Intente más tarde o pida al Administrador que la desbloquee."
)
MENSAJE_DESACTIVADA = "Su cuenta está desactivada. Comuníquese con el Administrador."


@dataclass(frozen=True)
class DatosInicioSesion:
    username: str
    clave: str


@dataclass(frozen=True)
class _Resultado:
    usuario: Usuario | None
    rechazo: str | None  # mensaje para el usuario si no pudo entrar


class IniciarSesion(CasoDeUso):
    """Devuelve el usuario si las credenciales son válidas; si no, lanza ValidacionNegocio.

    Un rechazo también escribe: suma el intento fallido y deja el evento en la auditoría. Si el
    error se lanzara dentro de la transacción, todo eso se revertiría. Por eso `aplicar` devuelve
    el rechazo como resultado y `ejecutar` lo convierte en error después de confirmar.
    """

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.usuarios = UsuarioRepositorio()
        self.politica = PoliticaDeBloqueo.desde_configuracion()
        self._eventos: list[EventoDominio] = []

    def ejecutar(self) -> Usuario:
        resultado = super().ejecutar()
        if resultado.rechazo:
            raise ValidacionNegocio(resultado.rechazo)
        return resultado.usuario

    def validar(self) -> None:
        if not self.datos.username.strip() or not self.datos.clave:
            raise ValidacionNegocio("Ingrese su usuario y su contraseña.")

    def aplicar(self) -> _Resultado:
        # 1. Busca al usuario (bloqueado, para que dos intentos simultáneos no se salten el conteo)
        ahora = self.reloj.ahora()
        username = normalizar_username(self.datos.username)
        usuario = self.usuarios.bloquear_por_username(username)
        if usuario is None:
            return self._rechazar(None, username, MENSAJE_GENERICO, "Usuario inexistente")

        # 2. Cuenta bloqueada (CA1.3): pasado el plazo se libera sola
        self.politica.liberar_si_vencio(usuario, ahora)
        if self.politica.esta_bloqueado(usuario, ahora):
            self.usuarios.guardar(usuario)
            return self._rechazar(usuario, username, MENSAJE_BLOQUEADA, "Cuenta bloqueada")

        # 3. Credenciales inválidas (CA1.2): suma el intento; el quinto bloquea
        if not usuario.check_password(self.datos.clave):
            self.politica.registrar_fallo(usuario, ahora)
            self.usuarios.guardar(usuario)
            return self._rechazar(usuario, username, MENSAJE_GENERICO, "Credenciales inválidas")

        # 4. Usuario desactivado (CA1.4): solo se avisa si la contraseña era correcta
        if not usuario.is_active:
            return self._rechazar(usuario, username, MENSAJE_DESACTIVADA, "Cuenta desactivada")

        # 5. Ingreso correcto (CA1.1)
        self.politica.reiniciar(usuario)
        self.usuarios.guardar(usuario)
        self._eventos.append(
            EventoDominio(
                nombre="InicioSesion",
                accion="INICIAR_SESION",
                entidad="usuario",
                entidad_id=usuario.pk,
                usuario_id=usuario.pk,
                direccion_ip=self.direccion_ip,
            )
        )
        return _Resultado(usuario, None)

    def eventos(self, resultado) -> list[EventoDominio]:
        return self._eventos

    def _rechazar(
        self, usuario: Usuario | None, username: str, mensaje: str, causa: str
    ) -> _Resultado:
        self._eventos.append(
            EventoDominio(
                nombre="InicioSesionFallido",
                accion="SESION_FALLIDA",
                entidad="usuario",
                entidad_id=usuario.pk if usuario else None,
                usuario_id=usuario.pk if usuario else None,
                valores_nuevos={"username": username},
                motivo=causa,
                direccion_ip=self.direccion_ip,
            )
        )
        return _Resultado(None, mensaje)
