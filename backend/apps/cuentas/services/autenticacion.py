"""Iniciar sesión · HU01 · CU-01.1 · RF01, RF02 · RNF22.

Secuencia: docs/modulos/M01-acceso-usuarios-catalogos/diagramas/secuencia/CU-01.1-*.md

No importa nada de `rest_framework`: el ingreso no sabe nada de HTTP. La vista abre la cookie de
sesión y `common.manejador_errores` traduce los errores a la respuesta de la API.
"""

from datetime import timedelta

from django.conf import settings
from django.db import transaction

from apps.cuentas.models import Usuario
from apps.cuentas.repositories import UsuarioRepositorio
from common.eventos import Accion, EventoDominio, PublicadorEventos, publicador_global
from common.excepciones import ValidacionNegocio
from common.reloj import Reloj, reloj_del_sistema

from .usuarios import normalizar_username

# PENDIENTE: P-01. Los intentos y los minutos del bloqueo pasan a leerse de parametro_sistema.
MAX_INTENTOS_FALLIDOS = settings.INTENTOS_FALLIDOS_BLOQUEO  # 5 (RNF22)
MINUTOS_BLOQUEO = settings.BLOQUEO_DURACION_MIN  # 30 (RNF22)

# Mensajes literales de CU-01.1. Las pruebas los comparan tal cual.
MENSAJE_CREDENCIALES_INVALIDAS = "Usuario o contraseña incorrectos."  # no dice cuál falló (CA1.2)
MENSAJE_CUENTA_BLOQUEADA = (
    "Su cuenta está bloqueada temporalmente por intentos fallidos. "
    "Intente más tarde o pida al Administrador que la desbloquee."
)
MENSAJE_CUENTA_DESACTIVADA = "Su cuenta está desactivada. Comuníquese con el Administrador."
MENSAJE_FALTAN_CREDENCIALES = "Ingrese su usuario y su contraseña."


def iniciar_sesion(
    username: str,
    clave: str,
    *,
    ip: str | None = None,
    publicador: PublicadorEventos = publicador_global,
    reloj: Reloj = reloj_del_sistema,
) -> Usuario:
    """CU-01.1 CA1.1 a CA1.4. Devuelve el usuario si las credenciales son válidas; si no, lanza
    ValidacionNegocio con el mensaje que corresponde.

    Orden de las comprobaciones (importa):
    1. Bloqueo ya vencido -> se limpia antes de revisar la contraseña.
    2. Usuario inexistente -> mismo mensaje que una clave incorrecta (CA1.2).
    3. Bloqueo vigente -> rechaza sin gastar otro intento.
    4. Clave incorrecta -> suma un intento; el quinto bloquea la cuenta 30 minutos (CA1.3).
    5. Cuenta desactivada con la clave correcta -> rechaza, sin contar como fallo (CA1.4).
    6. Éxito -> reinicia el contador y deja el evento de ingreso.

    El error se lanza DESPUÉS de la transacción: lanzado adentro, se revertirían el conteo del
    intento fallido y su evento, que justamente hay que conservar (CA1.3).
    """
    if not (username or "").strip() or not clave:
        raise ValidacionNegocio(MENSAJE_FALTAN_CREDENCIALES)
    username = normalizar_username(username)
    momento = reloj.ahora()

    with transaction.atomic():
        usuario = UsuarioRepositorio.obtener_por_username_para_actualizar(username)
        rechazo = _revisar_credenciales(usuario, clave, momento)
        if usuario is not None:
            usuario.save(update_fields=["intentos_fallidos", "bloqueado_hasta"])
        if rechazo is None:
            publicador.publicar(_evento_de_ingreso(usuario, ip))
        else:
            publicador.publicar(_evento_de_ingreso_fallido(usuario, username, rechazo[1], ip))

    if rechazo is not None:
        raise ValidacionNegocio(rechazo[0])
    return usuario


def _revisar_credenciales(usuario, clave: str, momento) -> tuple[str, str] | None:
    """Aplica los pasos 1 a 6 sobre el usuario (sin guardarlo) y devuelve el rechazo como
    (mensaje, motivo para la auditoría), o None si puede ingresar."""
    bloqueo_vencido = usuario is not None and usuario.bloqueado_hasta is not None
    if bloqueo_vencido and usuario.bloqueado_hasta <= momento:  # 1.
        usuario.bloqueado_hasta = None
        usuario.intentos_fallidos = 0

    if usuario is None:  # 2.
        return MENSAJE_CREDENCIALES_INVALIDAS, "Usuario inexistente"
    if usuario.bloqueado_hasta is not None:  # 3.
        return MENSAJE_CUENTA_BLOQUEADA, "Cuenta bloqueada"
    if not usuario.check_password(clave):  # 4.
        usuario.intentos_fallidos += 1
        if usuario.intentos_fallidos >= MAX_INTENTOS_FALLIDOS:
            usuario.bloqueado_hasta = momento + timedelta(minutes=MINUTOS_BLOQUEO)
        return MENSAJE_CREDENCIALES_INVALIDAS, "Credenciales inválidas"
    if not usuario.is_active:  # 5.
        return MENSAJE_CUENTA_DESACTIVADA, "Cuenta desactivada"
    usuario.intentos_fallidos = 0  # 6.
    usuario.bloqueado_hasta = None
    return None


def _evento_de_ingreso(usuario: Usuario, ip: str | None) -> EventoDominio:
    return EventoDominio(
        nombre="InicioSesion",
        accion=Accion.INICIAR_SESION,
        entidad="usuario",
        entidad_id=usuario.pk,
        usuario_id=usuario.pk,
        direccion_ip=ip,
    )


def _evento_de_ingreso_fallido(usuario, username: str, motivo: str, ip) -> EventoDominio:
    # PENDIENTE: P-03. Con un usuario inexistente, entidad_id queda vacío.
    return EventoDominio(
        nombre="InicioSesionFallido",
        accion=Accion.SESION_FALLIDA,
        entidad="usuario",
        entidad_id=usuario.pk if usuario else None,
        usuario_id=usuario.pk if usuario else None,
        valores_nuevos={"username": username},  # nunca la contraseña
        motivo=motivo,
        direccion_ip=ip,
    )
