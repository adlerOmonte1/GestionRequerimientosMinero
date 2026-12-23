"""Validaciones que comparten las apps: limpiar el texto que llega y comparar la versión (RN22)."""

from common.excepciones import ConflictoVersion

MENSAJE_CONFLICTO = "Otra persona cambió este registro: recargue para ver lo nuevo."


def limpiar_texto(texto: str | None) -> str | None:
    """'  para  el cargador ' → 'para el cargador'; '' → None."""
    return " ".join((texto or "").split()) or None


def exigir_version(registro, version: int | None) -> None:
    """RN22. El registro llega bloqueado: si su versión no es la que vio quien lo cambia, 409."""
    if registro.version != version:
        raise ConflictoVersion(MENSAJE_CONFLICTO)
