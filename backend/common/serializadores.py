"""Lectura del cuerpo de una petición con un serializer."""


def leer_cuerpo(clase_de_serializer, request, **opciones) -> dict:
    """Valida el cuerpo con un serializer y devuelve los datos limpios.

    Ejemplo: leer_cuerpo(CrearUsuarioSerializer, request)
             → {'username': 'jperez', 'nombres': 'Juan', 'rol': 'OFICINA', ...}
    Si el formato es inválido lanza ValidationError y ManejadorErrores responde 400 con los campos.
    Para ediciones parciales se pasa `partial=True`.
    """
    serializer = clase_de_serializer(data=request.data, **opciones)
    serializer.is_valid(raise_exception=True)
    return dict(serializer.validated_data)
