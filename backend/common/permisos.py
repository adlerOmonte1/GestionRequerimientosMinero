"""Autenticación y permisos de la API: cookie de sesión con CSRF (ADR-09), perfil (RNF11) y
clave temporal (CA3.4)."""

from drf_spectacular.extensions import OpenApiAuthenticationExtension
from rest_framework import exceptions
from rest_framework.authentication import SessionAuthentication
from rest_framework.permissions import BasePermission


class SesionConCookie(SessionAuthentication):
    """Igual que SessionAuthentication, pero sin sesión responde 401 (y no 403), como pide el
    diagrama de secuencia de CU-01.1 (CA1.5): el frontend pide iniciar sesión otra vez."""

    def authenticate_header(self, request):
        return "Session"


def exigir_csrf(request) -> None:
    """Comprueba el token CSRF en una ruta pública (iniciar sesión), donde DRF no lo revisa
    porque aún no hay usuario. Sin esto, un sitio ajeno podría iniciar sesión en nombre de otro."""
    try:
        SessionAuthentication().enforce_csrf(request)
    except exceptions.PermissionDenied as error:
        raise exceptions.PermissionDenied(
            "Falta o no es válido el token de seguridad (CSRF)."
        ) from error


class CsrfObligatorio(BasePermission):
    """Exige el token CSRF en una ruta pública. Se declara junto a AllowAny:

    def get_permissions(self):
        return [AllowAny(), CsrfObligatorio()]   # solo en la acción de iniciar sesión
    """

    def has_permission(self, request, view) -> bool:
        exigir_csrf(request)
        return True


class ClaveDefinitiva(BasePermission):
    """Tras un restablecimiento el usuario tiene `debe_cambiar_clave`. Mientras sea verdadero, la
    API solo admite las vistas que declaran `permite_clave_temporal = True`: ver quién es, cerrar
    sesión y cambiar la clave (CU-01.3 CA3.4)."""

    message = "Debe cambiar su contraseña temporal antes de continuar."

    def has_permission(self, request, view):
        usuario = request.user
        if not (usuario and usuario.is_authenticated and usuario.debe_cambiar_clave):
            return True
        return getattr(view, "permite_clave_temporal", False)


# --- Matriz de permisos por perfil (RF02, RNF11) -------------------------------------------------
# Es la única definición de quién puede qué: las vistas de cada app eligen una de estas clases.
# Vive en `common` y no en `cuentas` porque las otras apps no pueden importar `cuentas` (D08 §4.1);
# por eso los perfiles se nombran por su código, el mismo que guarda la tabla `rol`.

ADMINISTRADOR = "ADMINISTRADOR"
OFICINA = "OFICINA"
UNIDAD_MINERA = "UNIDAD_MINERA"


class _PermisoPorPerfil(BasePermission):
    perfiles: tuple[str, ...] = ()
    message = "Su perfil no tiene permiso para esta operación."

    def has_permission(self, request, view):
        usuario = request.user
        return bool(usuario and usuario.is_authenticated and usuario.tiene_rol(*self.perfiles))


class PuedeGestionarUsuarios(_PermisoPorPerfil):
    """W29 · CU-01.2 y CU-01.3."""

    perfiles = (ADMINISTRADOR,)


class PuedeGestionarCatalogos(_PermisoPorPerfil):
    """W30 · CU-01.4 y CU-01.5: agregar, editar, desactivar y activar valores."""

    perfiles = (ADMINISTRADOR,)


class PuedeRegistrarTalleres(_PermisoPorPerfil):
    """CU-07.5 CA5.1: la Oficina también agrega talleres."""

    perfiles = (ADMINISTRADOR, OFICINA)


class PuedeConfigurarParametros(_PermisoPorPerfil):
    """W31 · CU-01.6."""

    perfiles = (ADMINISTRADOR,)


class PuedeRegistrarVehiculos(_PermisoPorPerfil):
    """W21 · CU-05.1 (RF27)."""

    perfiles = (OFICINA,)


class PuedeVerVehiculos(_PermisoPorPerfil):
    """W21 y W16. La mina los necesita para despachar (CU-05.2 CA2.6) y el Administrador los
    consulta desde su menú (D05 §5.1)."""

    # PENDIENTE: P-18
    perfiles = (OFICINA, UNIDAD_MINERA, ADMINISTRADOR)


class PuedeRegistrarDespachos(_PermisoPorPerfil):
    """W16 · CU-05.2. La mina solo hacia la oficina (CA2.6): lo comprueba el servicio."""

    perfiles = (OFICINA, UNIDAD_MINERA)


class PuedeVerGuias(_PermisoPorPerfil):
    """W17 · CU-05.3."""

    perfiles = (OFICINA, UNIDAD_MINERA)


class PuedeVerHistorialDeVehiculos(_PermisoPorPerfil):
    """W21 · CU-05.4."""

    perfiles = (OFICINA, ADMINISTRADOR)


class PuedeConsultarAuditoria(_PermisoPorPerfil):
    """W28 · CU-09.4 (CA4.3)."""

    perfiles = (ADMINISTRADOR,)


class PuedeRegistrarPedidos(_PermisoPorPerfil):
    """W05 y W14 · CU-02.1 y CU-02.4."""

    perfiles = (UNIDAD_MINERA, OFICINA)


class PuedeAtenderPedidos(_PermisoPorPerfil):
    """W09 a W13 · HU03 y HU04: leer, decidir, asignar, comprar y reevaluar."""

    perfiles = (OFICINA,)


class PuedeResponderConsultas(_PermisoPorPerfil):
    """CU-02.7: responde la unidad minera."""

    perfiles = (UNIDAD_MINERA,)


class PuedeReportarFallas(_PermisoPorPerfil):
    """W23 · CU-07.1: reporta quien tiene el equipo, la unidad minera."""

    perfiles = (UNIDAD_MINERA,)


class PuedeRegistrarEquipos(_PermisoPorPerfil):
    """CU-07.1 CA1.2."""

    perfiles = (UNIDAD_MINERA, OFICINA)


class PuedeCambiarEtapas(_PermisoPorPerfil):
    """CU-07.2: la oficina, y la unidad minera en sus etapas (D03 §8.2)."""

    perfiles = (UNIDAD_MINERA, OFICINA)


class PuedeDarDeBajaEquipos(_PermisoPorPerfil):
    """W24 · CU-07.6."""

    perfiles = (OFICINA,)


class PuedeVerTiempos(_PermisoPorPerfil):
    """CU-07.7."""

    perfiles = (OFICINA, ADMINISTRADOR)


# --- Permisos por registro (CU-02.5 y CU-02.6) ---------------------------------------------------
# Reciben un pedido o un ítem; el ítem llega con su pedido.


def _pedido_de(pedido_o_item):
    return getattr(pedido_o_item, "pedido", pedido_o_item)


class EsSolicitanteDelPedido(BasePermission):
    """Corregir y agregar ítems es del solicitante (RF10)."""

    message = "Solo el solicitante del pedido puede hacer este cambio."

    def has_object_permission(self, request, view, pedido_o_item):
        return _pedido_de(pedido_o_item).usuario_solicitante_id == request.user.pk


class PuedeAnularEsePedido(BasePermission):
    """CU-02.6 CA6.5: el solicitante, quien registró el pedido o el Administrador."""

    message = "Solo el solicitante, quien registró el pedido o el Administrador puede anularlo."

    def has_object_permission(self, request, view, pedido_o_item):
        return puede_anular_el_pedido(request.user, _pedido_de(pedido_o_item))


def puede_anular_el_pedido(usuario, pedido) -> bool:
    propio = usuario.pk in (pedido.usuario_solicitante_id, pedido.usuario_registro_id)
    return propio or usuario.tiene_rol(ADMINISTRADOR)


def puede_ajustar_la_salida(usuario, despacho) -> bool:
    """CU-05.2 CA2.8: quien lo registró o la Oficina."""
    return usuario.pk == despacho.usuario_registro_id or usuario.tiene_rol(OFICINA)


def puede_anular_el_despacho(usuario, despacho) -> bool:
    """CU-05.5 CA5.1: quien lo registró, la Oficina o el Administrador."""
    propio = usuario.pk == despacho.usuario_registro_id
    return propio or usuario.tiene_rol(OFICINA, ADMINISTRADOR)


class PuedeAjustarEsaSalida(BasePermission):
    message = "Solo quien registró el despacho o la oficina puede ajustar la salida."

    def has_object_permission(self, request, view, despacho):
        return puede_ajustar_la_salida(request.user, despacho)


class PuedeAnularEseDespacho(BasePermission):
    message = "Solo quien lo registró, la oficina o el Administrador puede anular el despacho."

    def has_object_permission(self, request, view, despacho):
        return puede_anular_el_despacho(request.user, despacho)


class SesionConCookieExtension(OpenApiAuthenticationExtension):
    """Le explica a OpenAPI cómo se autentica la API: con la cookie de sesión de Django."""

    target_class = "common.permisos.SesionConCookie"
    name = "sesionCookie"

    def get_security_definition(self, auto_schema):
        return {"type": "apiKey", "in": "cookie", "name": "sessionid"}


class PuedeVerReportes(_PermisoPorPerfil):
    """W04 y W27 · CU-10.1 y CU-10.2."""

    perfiles = (ADMINISTRADOR,)


class PuedeExportarAExcel(_PermisoPorPerfil):
    """CU-10.3: exportar un reporte o una búsqueda."""

    perfiles = (ADMINISTRADOR,)
