"""ManejadorErrores (D08 §3.3): toda respuesta de error de la API tiene la misma forma.

    {"error": "ValidacionNegocio", "mensaje": "Texto en español", "campo": "username"}

`campo` aparece solo cuando el error se refiere a un campo; los errores de formato del
serializer llevan `campos` con la lista de problemas de cada uno.
"""

from django.core.exceptions import ObjectDoesNotExist
from rest_framework import exceptions
from rest_framework.response import Response
from rest_framework.views import exception_handler

from .excepciones import ErrorNegocio

# Error de DRF → (nombre que ve el frontend, mensaje por defecto cuando DRF no trae uno propio)
EQUIVALENCIAS = {
    exceptions.NotAuthenticated: ("NoAutenticado", "Inicie sesión para continuar."),
    exceptions.AuthenticationFailed: ("NoAutenticado", "Inicie sesión para continuar."),
    exceptions.PermissionDenied: ("SinPermiso", "Su perfil no tiene permiso para esta operación."),
    exceptions.NotFound: ("NoEncontrado", "El registro no existe."),
    exceptions.MethodNotAllowed: ("MetodoNoPermitido", "Esta operación no está disponible."),
}


def manejar_errores(error, contexto):
    """Convierte cualquier error de una vista en una respuesta JSON uniforme.

    Ejemplo: ValidacionNegocio("Ya existe.", campo="username") → 400 {"error": "ValidacionNegocio",
    ...}
    """
    if isinstance(error, ErrorNegocio):
        return responder_error_de_negocio(error)
    if isinstance(error, ObjectDoesNotExist):
        error = (
            exceptions.NotFound()
        )  # un registro que no existe es un 404, no un error del servidor
    respuesta = exception_handler(error, contexto)
    if respuesta is None:
        return None
    respuesta.data = escribir_cuerpo_del_error(error, respuesta.data)
    return respuesta


def responder_error_de_negocio(error: ErrorNegocio) -> Response:
    cuerpo = {"error": error.nombre, "mensaje": error.mensaje}
    if error.campo:
        cuerpo["campo"] = error.campo
    return Response(cuerpo, status=error.codigo_http)


def escribir_cuerpo_del_error(error, cuerpo_de_drf):
    """Da al cuerpo del error de DRF la forma del proyecto; los desconocidos quedan igual."""
    if isinstance(error, exceptions.ValidationError):
        return {
            "error": "ValidacionNegocio",
            "mensaje": "Revise los datos enviados.",
            "campos": cuerpo_de_drf,
        }
    for clase, (nombre, mensaje_por_defecto) in EQUIVALENCIAS.items():
        if isinstance(error, clase):
            return {"error": nombre, "mensaje": elegir_mensaje(error, clase, mensaje_por_defecto)}
    return cuerpo_de_drf


def elegir_mensaje(error, clase, mensaje_por_defecto: str) -> str:
    """Si el código del proyecto escribió un mensaje propio (el de un permiso, por ejemplo) se
    conserva;
    si es el texto por defecto de DRF, se usa el nuestro."""
    es_mensaje_propio = str(error.detail) != str(clase.default_detail)
    return str(error.detail) if es_mensaje_propio else mensaje_por_defecto
