"""Datos de la conexión que quedan en la auditoría."""


def ip_del_cliente(request) -> str | None:
    """IP de quien hace la petición, por ejemplo '190.12.34.56'.

    PENDIENTE: P-02. Detrás del proxy del servidor (HT03) habrá que leer X-Forwarded-For, solo de
    proxies de confianza.
    """
    if request is None:
        return None
    return request.META.get("REMOTE_ADDR")
