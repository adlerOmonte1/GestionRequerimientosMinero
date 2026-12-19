"""Gestión de usuarios y de la propia contraseña · HU01 · CU-01.2 y CU-01.3 · RF03, RF04.

Secuencias: docs/modulos/M01-acceso-usuarios-catalogos/diagramas/secuencia/CU-01.2-* y CU-01.3-*

Cada función es un caso de uso: abre su transacción, aplica la regla, guarda y publica el evento
dentro de ella. Si algo falla, nada se guarda ni se publica (CG6). Reciben el id del usuario y no
la instancia: la fila se lee y se bloquea dentro de la transacción. Nunca auditan una contraseña.
"""

from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError
from django.db import transaction

from apps.cuentas.models import Rol, Usuario
from apps.cuentas.reglas.usuarios import (
    exigir_otro_administrador,
    generar_clave_temporal,
    normalizar_username,
    validar_username,
)
from apps.cuentas.repositories import RolRepositorio, UsuarioRepositorio
from common.eventos import EventoDominio, PublicadorEventos, diferencias, publicador_global
from common.excepciones import ValidacionNegocio

MENSAJE_USUARIO_YA_REGISTRADO = "El nombre de usuario ya está registrado."
MENSAJE_PERFIL_NO_EXISTE = "El perfil indicado no existe."
MENSAJE_DATO_OBLIGATORIO = "Este dato es obligatorio."
MENSAJE_YA_DESACTIVADO = "El usuario ya está desactivado."
MENSAJE_YA_ACTIVO = "El usuario ya está activo."
MENSAJE_CLAVE_ACTUAL_INCORRECTA = "La contraseña actual no es correcta."
MENSAJE_CLAVE_NUEVA_IGUAL = "La contraseña nueva debe ser distinta de la actual."


def crear_usuario(
    usuario_nuevo: dict,
    autor: Usuario,
    *,
    ip: str | None = None,
    publicador: PublicadorEventos = publicador_global,
) -> tuple[Usuario, str]:
    """CU-01.2 · CA2.1 y CA2.2. El Administrador registra un usuario activo. No elige su
    contraseña: el sistema genera una temporal, que se muestra una sola vez y que el usuario debe
    cambiar al ingresar (RF04, CA3.4).

    Devuelve (usuario, clave_temporal).
    Ejemplo: {'username': 'JPerez', 'nombres': 'Juan', 'apellidos': 'Pérez', 'rol': 'OFICINA'}
             → usuario 'jperez' y la clave 'k7Hq9TzWb4Xe'.
    """
    username = normalizar_username(usuario_nuevo["username"])
    validar_username(username)
    nombres = usuario_nuevo["nombres"].strip()
    apellidos = usuario_nuevo["apellidos"].strip()
    if not nombres:
        raise ValidacionNegocio(MENSAJE_DATO_OBLIGATORIO, campo="nombres")
    if not apellidos:
        raise ValidacionNegocio(MENSAJE_DATO_OBLIGATORIO, campo="apellidos")
    rol = RolRepositorio.buscar_rol_por_nombre(usuario_nuevo["rol"])
    if rol is None:
        raise ValidacionNegocio(MENSAJE_PERFIL_NO_EXISTE, campo="rol")

    clave_temporal = generar_clave_temporal()
    with transaction.atomic():
        if UsuarioRepositorio.hay_usuario_con_username(username):
            raise ValidacionNegocio(MENSAJE_USUARIO_YA_REGISTRADO, campo="username")
        cargo = usuario_nuevo.get("cargo", "").strip()
        usuario = UsuarioRepositorio.crear_usuario(
            username, clave_temporal, nombres, apellidos, rol, cargo
        )
        publicador.publicar(
            EventoDominio(
                nombre="UsuarioCreado",
                accion="CREAR",
                entidad="usuario",
                entidad_id=usuario.pk,
                usuario_id=autor.pk,
                valores_nuevos={**_valores_para_auditar(usuario), "is_active": True},
                direccion_ip=ip,
            )
        )
    return usuario, clave_temporal


def editar_usuario(
    usuario_id: int,
    cambios: dict,
    autor: Usuario,
    *,
    ip: str | None = None,
    publicador: PublicadorEventos = publicador_global,
) -> Usuario:
    """CU-01.2 · CA2.5. Cambia nombres, apellidos, cargo o perfil; lo demás se ignora. El evento
    lleva solo lo que cambió, con su valor anterior y el nuevo.

    Ejemplo: {'cargo': 'Jefa de compras'} sobre cargo None → anterior {'cargo': None},
             nuevo {'cargo': 'Jefa de compras'}.
    """
    with transaction.atomic():
        usuario = UsuarioRepositorio.bloquear(usuario_id)
        valores_anteriores = _valores_para_auditar(usuario)

        for campo in ("nombres", "apellidos"):
            if campo in cambios:
                texto = (cambios[campo] or "").strip()
                if not texto:
                    raise ValidacionNegocio(MENSAJE_DATO_OBLIGATORIO, campo=campo)
                setattr(usuario, campo, texto)
        if "cargo" in cambios:
            usuario.cargo = (cambios["cargo"] or "").strip() or None
        if "rol" in cambios:
            _cambiar_perfil(usuario, cambios["rol"])

        anteriores, nuevos = diferencias(valores_anteriores, _valores_para_auditar(usuario))
        UsuarioRepositorio.guardar(usuario)
        if nuevos:
            publicador.publicar(
                EventoDominio(
                    nombre="UsuarioEditado",
                    accion="MODIFICAR",
                    entidad="usuario",
                    entidad_id=usuario.pk,
                    usuario_id=autor.pk,
                    valores_anteriores=anteriores,
                    valores_nuevos=nuevos,
                    direccion_ip=ip,
                )
            )
    return usuario


def desactivar_usuario(
    usuario_id: int,
    autor: Usuario,
    *,
    ip: str | None = None,
    publicador: PublicadorEventos = publicador_global,
) -> Usuario:
    """CU-01.2 · CA2.3, CA2.4 y CA2.5 · RN19. Baja lógica: el usuario ya no ingresa, pero sus
    registros y su historial se conservan. Nunca se borra.

    Ejemplo: desactivar_usuario(7, administrador) → el usuario 7 queda inactivo.
    """
    with transaction.atomic():
        usuario = UsuarioRepositorio.bloquear(usuario_id)
        if not usuario.is_active:
            raise ValidacionNegocio(MENSAJE_YA_DESACTIVADO)
        if usuario.rol.nombre == Rol.Nombre.ADMINISTRADOR:
            otros = UsuarioRepositorio.contar_administradores_activos(excluyendo_id=usuario.pk)
            exigir_otro_administrador(otros)  # CA2.5
        usuario.is_active = False
        UsuarioRepositorio.guardar(usuario)
        publicador.publicar(
            EventoDominio(
                nombre="UsuarioDesactivado",
                accion="DESACTIVAR",
                entidad="usuario",
                entidad_id=usuario.pk,
                usuario_id=autor.pk,
                valores_anteriores={"is_active": True},
                valores_nuevos={"is_active": False},
                direccion_ip=ip,
            )
        )
    return usuario


def activar_usuario(
    usuario_id: int,
    autor: Usuario,
    *,
    ip: str | None = None,
    publicador: PublicadorEventos = publicador_global,
) -> Usuario:
    """CU-01.2 · CA2.3. Deshace una desactivación: el usuario vuelve a ingresar con su contraseña
    de siempre.

    Ejemplo: activar_usuario(7, administrador) → el usuario 7 queda activo.
    """
    with transaction.atomic():
        usuario = UsuarioRepositorio.bloquear(usuario_id)
        if usuario.is_active:
            raise ValidacionNegocio(MENSAJE_YA_ACTIVO)
        usuario.is_active = True
        UsuarioRepositorio.guardar(usuario)
        publicador.publicar(
            EventoDominio(
                nombre="UsuarioActivado",
                accion="MODIFICAR",
                entidad="usuario",
                entidad_id=usuario.pk,
                usuario_id=autor.pk,
                valores_anteriores={"is_active": False},
                valores_nuevos={"is_active": True},
                direccion_ip=ip,
            )
        )
    return usuario


def restablecer_clave(
    usuario_id: int,
    autor: Usuario,
    *,
    ip: str | None = None,
    publicador: PublicadorEventos = publicador_global,
) -> tuple[Usuario, str]:
    """CU-01.3 · CA3.4 · RF04 · ADR-18 (sin correo). Genera una contraseña temporal, exige
    cambiarla al ingresar y desbloquea la cuenta. Devuelve (usuario, clave_temporal).

    Ejemplo: restablecer al usuario 7 → clave 'k7Hq9TzWb4Xe', 0 intentos y sin bloqueo.
    """
    clave_temporal = generar_clave_temporal()
    with transaction.atomic():
        usuario = UsuarioRepositorio.bloquear(usuario_id)
        usuario.set_password(clave_temporal)  # cifrada; cierra además las sesiones del usuario
        usuario.debe_cambiar_clave = True
        usuario.intentos_fallidos = 0
        usuario.bloqueado_hasta = None
        UsuarioRepositorio.guardar(usuario)
        publicador.publicar(
            EventoDominio(
                nombre="ClaveRestablecida",
                accion="MODIFICAR",
                entidad="usuario",
                entidad_id=usuario.pk,
                usuario_id=autor.pk,
                valores_nuevos={"debe_cambiar_clave": True},  # nunca la clave, ni cifrada
                direccion_ip=ip,
            )
        )
    return usuario, clave_temporal


def cambiar_clave(
    usuario_id: int,
    clave_actual: str,
    clave_nueva: str,
    *,
    ip: str | None = None,
    publicador: PublicadorEventos = publicador_global,
) -> Usuario:
    """CU-01.3 · CA3.4 · RF04 · RNF10. El usuario cambia su propia contraseña y deja de estar
    obligado a cambiarla.

    Ejemplo: cambiar_clave(7, 'k7Hq9TzWb4Xe', 'Nueva-clave-456') → clave nueva guardada cifrada.
    """
    if not clave_actual:
        raise ValidacionNegocio("Ingrese su contraseña actual.", campo="clave_actual")
    if not clave_nueva:
        raise ValidacionNegocio("Ingrese la contraseña nueva.", campo="clave_nueva")

    with transaction.atomic():
        usuario = UsuarioRepositorio.bloquear(usuario_id)
        if not usuario.check_password(clave_actual):
            raise ValidacionNegocio(MENSAJE_CLAVE_ACTUAL_INCORRECTA, campo="clave_actual")
        if clave_actual == clave_nueva:
            raise ValidacionNegocio(MENSAJE_CLAVE_NUEVA_IGUAL, campo="clave_nueva")
        try:
            validate_password(clave_nueva, usuario)  # longitud y claves comunes (RNF10)
        except ValidationError as error:
            raise ValidacionNegocio(" ".join(error.messages), campo="clave_nueva") from error

        usuario.set_password(clave_nueva)
        usuario.debe_cambiar_clave = False
        UsuarioRepositorio.guardar(usuario)
        publicador.publicar(
            EventoDominio(
                nombre="ClaveCambiada",
                accion="MODIFICAR",
                entidad="usuario",
                entidad_id=usuario.pk,
                usuario_id=usuario.pk,
                valores_nuevos={"debe_cambiar_clave": False},  # nunca el valor de la contraseña
                direccion_ip=ip,
            )
        )
    return usuario


def _valores_para_auditar(usuario: Usuario) -> dict:
    """Los datos del usuario que se comparan y se guardan en la auditoría. Sin contraseña."""
    return {
        "username": usuario.username,
        "nombres": usuario.nombres,
        "apellidos": usuario.apellidos,
        "rol": usuario.rol.nombre,
        "cargo": usuario.cargo,
    }


def _cambiar_perfil(usuario: Usuario, nombre_del_perfil: str) -> None:
    """CA2.5: el único Administrador activo no puede cambiar de perfil."""
    rol_nuevo = RolRepositorio.buscar_rol_por_nombre(nombre_del_perfil or "")
    if rol_nuevo is None:
        raise ValidacionNegocio(MENSAJE_PERFIL_NO_EXISTE, campo="rol")
    es_administrador_activo = usuario.rol.nombre == Rol.Nombre.ADMINISTRADOR and usuario.is_active
    if es_administrador_activo and rol_nuevo.nombre != usuario.rol.nombre:
        otros = UsuarioRepositorio.contar_administradores_activos(excluyendo_id=usuario.pk)
        exigir_otro_administrador(otros)
    usuario.rol = rol_nuevo
