"""Iniciar sesión · HU01 · CU-01.1 · RF01, RF02 · RNF22 · CA1.1 a CA1.4.

Secuencia: docs/modulos/M01-acceso-usuarios-catalogos/diagramas/secuencia/CU-01.1-*.md

No importa nada de `rest_framework`: las reglas del ingreso no saben nada de HTTP. La vista abre la
cookie de sesión y `common.manejador_errores` traduce los errores a la respuesta de la API.
"""

import datetime as dt

from django.conf import settings
from django.db import transaction

from apps.cuentas.models import Usuario
from apps.cuentas.reglas.usuarios import normalizar_username
from apps.cuentas.repositories import UsuarioRepositorio
from common.eventos import EventoDominio, PublicadorEventos, publicador_global
from common.excepciones import ValidacionNegocio
from common.reloj import Reloj, hora_lima

# Mensajes literales de CU-01.1. Las pruebas los comparan tal cual.
# No dice cuál dato falló (CA1.2)
MENSAJE_CREDENCIALES_INVALIDAS = "Usuario o contraseña incorrectos."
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
    reloj: Reloj = hora_lima,
) -> Usuario:
    """HU01 · CU-01.1 · CA1.1 a CA1.4. Devuelve el usuario si las credenciales son válidas; si
    no, lanza ValidacionNegocio con el mensaje que corresponde.

    Es una sola función larga a propósito: el ingreso es un proceso completo y se lee de arriba
    abajo, en el orden en que se decide (ADR-19).

    Orden de las comprobaciones (importa):
    1. Bloqueo ya vencido -> se limpia antes de revisar la contraseña.
    2. Usuario inexistente -> mismo mensaje que una clave incorrecta (CA1.2).
    3. Bloqueo vigente -> rechaza sin gastar otro intento.
    4. Clave incorrecta -> suma un intento; el quinto bloquea la cuenta (CA1.3).
    5. Cuenta desactivada con la clave correcta -> rechaza, sin contar como fallo (CA1.4).
    6. Éxito -> reinicia el contador y deja el evento de ingreso.

    Ejemplo: 5 intentos fallidos seguidos a las 10:00 → el 6.º, aun con la clave correcta, recibe
    MENSAJE_CUENTA_BLOQUEADA, y la cuenta queda bloqueada hasta las 10:30.

    El error se lanza DESPUÉS de la transacción: lanzado adentro, se revertirían el conteo del
    intento fallido y su evento, que justamente hay que conservar (CA1.3).
    """
    if not username.strip() or not clave:
        raise ValidacionNegocio(MENSAJE_FALTAN_CREDENCIALES)

    momento = reloj.ahora()
    username = normalizar_username(username)
    rechazo: ValidacionNegocio | None = None
    motivo_del_rechazo = ""

    with transaction.atomic():
        usuario = UsuarioRepositorio.bloquear_por_username(username)

        # 1. Un bloqueo que ya venció se limpia antes de revisar nada más
        bloqueo_vencido = (
            usuario is not None
            and usuario.bloqueado_hasta is not None
            and usuario.bloqueado_hasta <= momento
        )
        if bloqueo_vencido:
            usuario.bloqueado_hasta = None
            usuario.intentos_fallidos = 0

        if usuario is None:
            # 2. Usuario inexistente: mismo mensaje que una clave incorrecta
            rechazo = ValidacionNegocio(MENSAJE_CREDENCIALES_INVALIDAS)
            motivo_del_rechazo = "Usuario inexistente"
        elif usuario.bloqueado_hasta is not None:
            # 3. Bloqueo vigente: no se gasta otro intento
            rechazo = ValidacionNegocio(MENSAJE_CUENTA_BLOQUEADA)
            motivo_del_rechazo = "Cuenta bloqueada"
            UsuarioRepositorio.guardar(usuario)
        elif not usuario.check_password(clave):
            # 4. Clave incorrecta: suma un intento y al quinto bloquea
            usuario.intentos_fallidos += 1
            if usuario.intentos_fallidos >= settings.INTENTOS_FALLIDOS_BLOQUEO:
                minutos = settings.BLOQUEO_DURACION_MIN
                usuario.bloqueado_hasta = momento + dt.timedelta(minutes=minutos)
            UsuarioRepositorio.guardar(usuario)
            rechazo = ValidacionNegocio(MENSAJE_CREDENCIALES_INVALIDAS)
            motivo_del_rechazo = "Credenciales inválidas"
        elif not usuario.is_active:
            # 5. Clave correcta pero cuenta desactivada: no cuenta como fallo
            rechazo = ValidacionNegocio(MENSAJE_CUENTA_DESACTIVADA)
            motivo_del_rechazo = "Cuenta desactivada"
        else:
            # 6. Ingreso correcto
            usuario.intentos_fallidos = 0
            usuario.bloqueado_hasta = None
            UsuarioRepositorio.guardar(usuario)

        if rechazo is None:
            evento = EventoDominio(
                nombre="InicioSesion",
                accion="INICIAR_SESION",
                entidad="usuario",
                entidad_id=usuario.pk,
                usuario_id=usuario.pk,
                direccion_ip=ip,
            )
        else:
            evento = EventoDominio(
                nombre="InicioSesionFallido",
                accion="SESION_FALLIDA",
                entidad="usuario",
                entidad_id=usuario.pk if usuario else None,
                usuario_id=usuario.pk if usuario else None,
                valores_nuevos={"username": username},  # nunca la contraseña
                motivo=motivo_del_rechazo,
                direccion_ip=ip,
            )
        publicador.publicar(evento)

    if rechazo is not None:
        raise rechazo
    return usuario
