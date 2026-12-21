"""Gestión de usuarios y de la propia contraseña · HU01 · CU-01.2 y CU-01.3 · RF03, RF04.

Secuencias: docs/modulos/M01-acceso-usuarios-catalogos/diagramas/secuencia/CU-01.2-* y CU-01.3-*

Las funciones reciben el usuario ya resuelto por la vista: la búsqueda por id y el 404 son asunto de
HTTP, no del negocio. Toda operación queda en un evento de auditoría, nunca con una contraseña.
"""

import re
import secrets
import string

from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError
from django.db import transaction

from apps.cuentas.models import Rol, Usuario
from apps.cuentas.repositories import RolRepositorio, UsuarioRepositorio
from common.eventos import (
    Accion,
    EventoDominio,
    PublicadorEventos,
    diferencias,
    publicador_global,
)
from common.excepciones import ValidacionNegocio

# Mensajes de CU-01.2 y CU-01.3. Las pruebas los comparan tal cual.
MENSAJE_USERNAME_INVALIDO = (
    "El nombre de usuario debe tener de 3 a 50 caracteres: letras sin tilde, números, punto, "
    "guion o guion bajo."
)
MENSAJE_USUARIO_YA_REGISTRADO = "El nombre de usuario ya está registrado."
MENSAJE_PERFIL_NO_EXISTE = "El perfil indicado no existe."
MENSAJE_DATO_OBLIGATORIO = "Este dato es obligatorio."
MENSAJE_YA_DESACTIVADO = "El usuario ya está desactivado."
MENSAJE_YA_ACTIVO = "El usuario ya está activo."
MENSAJE_UNICO_ADMINISTRADOR = (
    "No se puede desactivar ni cambiar el perfil del único Administrador activo."
)
MENSAJE_CLAVE_ACTUAL_INCORRECTA = "La contraseña actual no es correcta."
MENSAJE_CLAVE_NUEVA_IGUAL = "La contraseña nueva debe ser distinta de la actual."
MENSAJE_CLAVE_CAMBIADA = "Su contraseña se actualizó."

_USERNAME = re.compile(r"^[a-z0-9._-]{3,50}$")
LONGITUD_CLAVE_TEMPORAL = 12
# Sin letras ni números que se confunden al leerlos o dictarlos: 0/O, 1/l/I.
_ALFABETO_TEMPORAL = "".join(
    caracter for caracter in string.ascii_letters + string.digits if caracter not in "lIO01"
)


def normalizar_username(username: str) -> str:
    """CU-01.2 CA2.2. Minúsculas y sin espacios en los extremos: '  JPerez ' → 'jperez' (CA2.2)."""
    return (username or "").strip().lower()


def validar_username(username: str) -> None:
    """CU-01.2 CA2.1. De 3 a 50 letras sin tilde, números, punto, guion o guion bajo."""
    if not _USERNAME.match(username):
        raise ValidacionNegocio(MENSAJE_USERNAME_INVALIDO, campo="username")


def _texto_obligatorio(datos: dict, campo: str) -> str:
    texto = (datos.get(campo) or "").strip()
    if not texto:
        raise ValidacionNegocio(MENSAJE_DATO_OBLIGATORIO, campo=campo)
    return texto


def _resolver_rol(nombre: str) -> Rol:
    rol = RolRepositorio.obtener_por_nombre(nombre or "")
    if rol is None:
        raise ValidacionNegocio(MENSAJE_PERFIL_NO_EXISTE, campo="rol")
    return rol


def _exigir_otro_administrador(usuario: Usuario) -> None:
    """CA2.5: el sistema no se queda sin un Administrador activo."""
    if UsuarioRepositorio.contar_administradores_activos(excluir_id=usuario.pk) == 0:
        raise ValidacionNegocio(MENSAJE_UNICO_ADMINISTRADOR)


def _generar_clave_temporal() -> str:
    """Doce letras y números al azar, con al menos uno de cada (por ejemplo, 'k7Hq9TzWb4Xe')."""
    while True:
        clave = "".join(secrets.choice(_ALFABETO_TEMPORAL) for _ in range(LONGITUD_CLAVE_TEMPORAL))
        if any(caracter.isdigit() for caracter in clave) and any(
            caracter.isalpha() for caracter in clave
        ):
            return clave


def _datos(usuario: Usuario) -> dict:
    """Lo que se audita del usuario. Nunca la contraseña."""
    return {
        "username": usuario.username,
        "nombres": usuario.nombres,
        "apellidos": usuario.apellidos,
        "rol": usuario.rol.nombre,
        "cargo": usuario.cargo,
    }


def _evento(nombre, accion, usuario, autor, ip, *, anteriores=None, nuevos=None) -> EventoDominio:
    return EventoDominio(
        nombre=nombre,
        accion=accion,
        entidad="usuario",
        entidad_id=usuario.pk,
        usuario_id=autor.pk,
        valores_anteriores=anteriores,
        valores_nuevos=nuevos,
        direccion_ip=ip,
    )


def crear_usuario(
    datos: dict,
    autor: Usuario,
    *,
    ip: str | None = None,
    publicador: PublicadorEventos = publicador_global,
) -> tuple[Usuario, str]:
    """CU-01.2 CA2.1 y CA2.2. El Administrador registra un usuario activo. No elige su contraseña:
    el sistema genera una temporal, que se muestra una sola vez y que el usuario debe cambiar al
    ingresar (RF04, CA3.4). Devuelve (usuario, clave_temporal)."""
    username = normalizar_username(datos["username"])
    validar_username(username)
    nombres = _texto_obligatorio(datos, "nombres")
    apellidos = _texto_obligatorio(datos, "apellidos")
    rol = _resolver_rol(datos["rol"])
    if UsuarioRepositorio.existe_username(username):
        raise ValidacionNegocio(MENSAJE_USUARIO_YA_REGISTRADO, campo="username")

    clave_temporal = _generar_clave_temporal()
    with transaction.atomic():
        usuario = Usuario(
            username=username,
            nombres=nombres,
            apellidos=apellidos,
            rol=rol,
            cargo=(datos.get("cargo") or "").strip() or None,
            debe_cambiar_clave=True,
        )
        usuario.set_password(clave_temporal)
        usuario.save()
        publicador.publicar(
            _evento(
                "UsuarioCreado",
                Accion.CREAR,
                usuario,
                autor,
                ip,
                nuevos={**_datos(usuario), "is_active": True},
            )  # fmt: skip
        )
    return usuario, clave_temporal


def crear_primer_administrador(
    rol: Rol,
    username: str,
    nombres: str,
    apellidos: str,
    clave: str,
    *,
    publicador: PublicadorEventos = publicador_global,
) -> Usuario:
    """CU-09.1 CA1.1. El primer Administrador lo crea el sistema, con el comando
    `crear_administrador`: nadie ha iniciado sesión todavía, así que el evento no lleva autor."""
    with transaction.atomic():
        usuario = Usuario.objects.create_user(username, clave, nombres, apellidos, rol)
        publicador.publicar(
            EventoDominio(
                nombre="UsuarioCreado",
                accion=Accion.CREAR,
                entidad="usuario",
                entidad_id=usuario.pk,
                valores_nuevos={**_datos(usuario), "is_active": True},
            )
        )
    return usuario


def actualizar_usuario(
    usuario: Usuario,
    datos: dict,
    autor: Usuario,
    *,
    ip: str | None = None,
    publicador: PublicadorEventos = publicador_global,
) -> Usuario:
    """CU-01.2 CA2.5. Cambia nombres, apellidos, cargo o perfil; lo demás se ignora. El evento
    lleva solo lo que cambió, con su valor anterior y el nuevo."""
    anteriores = _datos(usuario)
    for campo in ("nombres", "apellidos"):
        if campo in datos:
            setattr(usuario, campo, _texto_obligatorio(datos, campo))
    if "cargo" in datos:
        usuario.cargo = (datos["cargo"] or "").strip() or None
    if "rol" in datos:
        rol_nuevo = _resolver_rol(datos["rol"])
        es_administrador_activo = usuario.tiene_rol(Rol.ADMINISTRADOR) and usuario.is_active
        if es_administrador_activo and rol_nuevo.nombre != Rol.ADMINISTRADOR:
            _exigir_otro_administrador(usuario)
        usuario.rol = rol_nuevo

    with transaction.atomic():
        usuario.save()
        antes, despues = diferencias(anteriores, _datos(usuario))
        if despues:
            publicador.publicar(
                _evento(
                    "UsuarioEditado",
                    Accion.MODIFICAR,
                    usuario,
                    autor,
                    ip,
                    anteriores=antes,
                    nuevos=despues,
                )  # fmt: skip
            )
    return usuario


def desactivar_usuario(
    usuario: Usuario,
    autor: Usuario,
    *,
    ip: str | None = None,
    publicador: PublicadorEventos = publicador_global,
) -> Usuario:
    """CU-01.2 CA2.3, CA2.4 y CA2.5 · RN19. Baja lógica: el usuario ya no ingresa, pero sus
    registros y su historial se conservan. Nunca se borra."""
    if not usuario.is_active:
        raise ValidacionNegocio(MENSAJE_YA_DESACTIVADO)
    if usuario.tiene_rol(Rol.ADMINISTRADOR):
        _exigir_otro_administrador(usuario)
    with transaction.atomic():
        usuario.is_active = False
        usuario.save(update_fields=["is_active"])
        publicador.publicar(
            _evento(
                "UsuarioDesactivado",
                Accion.DESACTIVAR,
                usuario,
                autor,
                ip,
                anteriores={"is_active": True},
                nuevos={"is_active": False},
            )  # fmt: skip
        )
    return usuario


def activar_usuario(
    usuario: Usuario,
    autor: Usuario,
    *,
    ip: str | None = None,
    publicador: PublicadorEventos = publicador_global,
) -> Usuario:
    """CU-01.2 CA2.3. Deshace una desactivación: vuelve a ingresar con su contraseña de siempre."""
    if usuario.is_active:
        raise ValidacionNegocio(MENSAJE_YA_ACTIVO)
    with transaction.atomic():
        usuario.is_active = True
        usuario.save(update_fields=["is_active"])
        publicador.publicar(
            _evento(
                "UsuarioActivado",
                Accion.MODIFICAR,
                usuario,
                autor,
                ip,
                anteriores={"is_active": False},
                nuevos={"is_active": True},
            )  # fmt: skip
        )
    return usuario


def restablecer_clave(
    usuario: Usuario,
    autor: Usuario,
    *,
    ip: str | None = None,
    publicador: PublicadorEventos = publicador_global,
) -> str:
    """CU-01.3 CA3.4 · RF04 · ADR-18 (sin correo). Genera una contraseña temporal, exige cambiarla
    al ingresar y desbloquea la cuenta. Devuelve la clave temporal, que la vista muestra una sola
    vez y que no se guarda legible en ningún lado."""
    clave_temporal = _generar_clave_temporal()
    debia_cambiarla = usuario.debe_cambiar_clave
    with transaction.atomic():
        usuario.set_password(clave_temporal)  # cifrada; cierra además las sesiones del usuario
        usuario.debe_cambiar_clave = True
        usuario.intentos_fallidos = 0
        usuario.bloqueado_hasta = None
        usuario.save(
            update_fields=["password", "debe_cambiar_clave", "intentos_fallidos", "bloqueado_hasta"]
        )
        publicador.publicar(
            _evento(
                "ClaveRestablecida",
                Accion.MODIFICAR,
                usuario,
                autor,
                ip,
                anteriores={"debe_cambiar_clave": debia_cambiarla},
                nuevos={"debe_cambiar_clave": True},
            )  # fmt: skip
        )
    return clave_temporal


def cambiar_clave_propia(
    usuario: Usuario,
    clave_actual: str,
    clave_nueva: str,
    *,
    ip: str | None = None,
    publicador: PublicadorEventos = publicador_global,
) -> Usuario:
    """CU-01.3 CA3.4 · RF04 · RNF10. El usuario cambia su propia contraseña y deja de estar
    obligado a cambiarla."""
    if not clave_actual:
        raise ValidacionNegocio("Ingrese su contraseña actual.", campo="clave_actual")
    if not clave_nueva:
        raise ValidacionNegocio("Ingrese la contraseña nueva.", campo="clave_nueva")
    if not usuario.check_password(clave_actual):
        raise ValidacionNegocio(MENSAJE_CLAVE_ACTUAL_INCORRECTA, campo="clave_actual")
    if clave_actual == clave_nueva:
        raise ValidacionNegocio(MENSAJE_CLAVE_NUEVA_IGUAL, campo="clave_nueva")
    try:
        validate_password(clave_nueva, usuario)  # longitud y claves comunes (RNF10)
    except ValidationError as error:
        raise ValidacionNegocio(" ".join(error.messages), campo="clave_nueva") from error

    debia_cambiarla = usuario.debe_cambiar_clave
    with transaction.atomic():
        usuario.set_password(clave_nueva)
        usuario.debe_cambiar_clave = False
        usuario.save(update_fields=["password", "debe_cambiar_clave"])
        publicador.publicar(
            _evento(
                "ClaveCambiada",
                Accion.MODIFICAR,
                usuario,
                usuario,
                ip,
                anteriores={"debe_cambiar_clave": debia_cambiarla},
                nuevos={"debe_cambiar_clave": False},
            )  # fmt: skip
        )
    return usuario
