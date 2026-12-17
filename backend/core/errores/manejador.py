"""ManejadorErrores (D08 §3.3): toda respuesta de error de la API tiene la misma forma.

    {"error": "ValidacionNegocio", "mensaje": "Texto en español", "campo": "username"}

`campo` aparece solo cuando el error se refiere a un campo; los errores de formato del
serializer llevan `campos` con la lista de problemas de cada uno.
"""

from django.core.exceptions import ObjectDoesNotExist
from rest_framework import exceptions
from rest_framework.response import Response
from rest_framework.views import exception_handler

from .errores import ErrorNegocio

# Error de DRF → (nombre que ve el frontend, mensaje por defecto cuando DRF no trae uno propio)
EQUIVALENCIAS = {
    exceptions.NotAuthenticated: ("NoAutenticado", "Inicie sesión para continuar."),
    exceptions.AuthenticationFailed: ("NoAutenticado", "Inicie sesión para continuar."),
    exceptions.PermissionDenied: ("SinPermiso", "Su perfil no tiene permiso para esta operación."),
    exceptions.NotFound: ("NoEncontrado", "El registro no existe."),
    exceptions.MethodNotAllowed: ("MetodoNoPermitido", "Esta operación no está disponible."),
}


def manejar_errores(exc, contexto):
    """Convierte cualquier error de una vista en una respuesta JSON uniforme."""
    # 1. Errores de negocio: los lanzan los casos de uso
    if isinstance(exc, ErrorNegocio):
        cuerpo = {"error": exc.nombre, "mensaje": exc.mensaje}
        if exc.campo:
            cuerpo["campo"] = exc.campo
        return Response(cuerpo, status=exc.codigo_http)

    # 2. Un registro que no existe es un 404, no un error del servidor
    if isinstance(exc, ObjectDoesNotExist):
        exc = exceptions.NotFound()

    respuesta = exception_handler(exc, contexto)
    if respuesta is None:
        return None

    # 3. Errores de formato del serializer: se agrupan por campo
    if isinstance(exc, exceptions.ValidationError):
        respuesta.data = {
            "error": "ValidacionNegocio",
            "mensaje": "Revise los datos enviados.",
            "campos": respuesta.data,
        }
        return respuesta

    # 4. Los demás errores de DRF con el mismo formato. Si el código del proyecto escribió un
    #    mensaje propio (el de un permiso, por ejemplo) se conserva; si es el texto por defecto
    #    de DRF, se usa el nuestro.
    for clase, (nombre, mensaje_por_defecto) in EQUIVALENCIAS.items():
        if isinstance(exc, clase):
            es_propio = str(exc.detail) != str(clase.default_detail)
            mensaje = str(exc.detail) if es_propio else mensaje_por_defecto
            respuesta.data = {"error": nombre, "mensaje": mensaje}
            break
    return respuesta
