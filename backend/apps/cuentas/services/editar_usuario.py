"""EditarUsuario · HU01 · CU-01.2 · RF03 · CA2.5. No cambia el nombre de usuario ni el estado."""

from dataclasses import dataclass

from apps.cuentas.domain.reglas_de_usuario import exigir_otro_administrador
from apps.cuentas.models import Rol, Usuario
from apps.cuentas.repositories import RolRepositorio, UsuarioRepositorio
from core.casos_de_uso import CasoDeUso
from core.errores import ValidacionNegocio
from core.eventos import EventoDominio

CAMPOS_EDITABLES = ("nombres", "apellidos", "cargo", "rol")


@dataclass(frozen=True)
class DatosEdicionUsuario:
    usuario_id: int
    # solo los campos a cambiar; lo que no esté en CAMPOS_EDITABLES se ignora
    cambios: dict


class EditarUsuario(CasoDeUso):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.usuarios = UsuarioRepositorio()
        self.roles = RolRepositorio()
        self._anteriores: dict = {}
        self._nuevos: dict = {}

    def aplicar(self) -> Usuario:
        usuario = self.usuarios.bloquear(self.datos.usuario_id)

        # 1. Qué cambia de verdad: se compara cada campo con lo guardado
        for campo in CAMPOS_EDITABLES:
            if campo not in self.datos.cambios:
                continue
            nuevo = self._limpiar(campo, self.datos.cambios[campo])
            actual = usuario.rol.nombre if campo == "rol" else getattr(usuario, campo)
            if nuevo != actual:
                self._anteriores[campo] = actual
                self._nuevos[campo] = nuevo

        # 2. Regla del perfil (CA2.5): el único Administrador activo no puede cambiar de perfil
        if "rol" in self._nuevos:
            if usuario.rol.nombre == Rol.Nombre.ADMINISTRADOR and usuario.is_active:
                exigir_otro_administrador(
                    self.usuarios.contar_administradores_activos(excluyendo_id=usuario.pk)
                )
            usuario.rol = self.roles.por_nombre(self._nuevos["rol"])

        # 3. Guarda el resto de los campos
        for campo in ("nombres", "apellidos", "cargo"):
            if campo in self._nuevos:
                setattr(usuario, campo, self._nuevos[campo])
        return self.usuarios.guardar(usuario)

    def eventos(self, resultado: Usuario) -> list[EventoDominio]:
        if not self._nuevos:
            return []
        return [
            EventoDominio(
                nombre="UsuarioEditado",
                accion="MODIFICAR",
                entidad="usuario",
                entidad_id=resultado.pk,
                usuario_id=self.actor.pk,
                valores_anteriores=self._anteriores,
                valores_nuevos=self._nuevos,
                direccion_ip=self.direccion_ip,
            )
        ]

    def _limpiar(self, campo: str, valor):
        """Recorta espacios y valida lo obligatorio.

        Ejemplo: ' Ana ' → 'Ana'; un cargo vacío → None.
        """
        texto = (valor or "").strip()
        if campo in ("nombres", "apellidos") and not texto:
            raise ValidacionNegocio("Este dato es obligatorio.", campo=campo)
        if campo == "rol" and texto not in Rol.Nombre.values:
            raise ValidacionNegocio("El perfil indicado no existe.", campo="rol")
        return texto or None if campo == "cargo" else texto
