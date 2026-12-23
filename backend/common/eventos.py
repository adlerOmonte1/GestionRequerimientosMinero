"""Eventos de dominio (Observer, D08 §3.2): lo que un servicio avisa que ocurrió.

Los servicios publican sus eventos con `publicador_global`. La app de auditoría (módulo 3) y la de
notificaciones (módulo 6) se suscriben; los servicios no las conocen.

`Accion` es el dominio cerrado del campo `accion` de evento_auditoria (D07).
"""

from collections.abc import Callable
from dataclasses import dataclass


class Accion:
    CREAR = "CREAR"
    MODIFICAR = "MODIFICAR"
    CAMBIAR_ESTADO = "CAMBIAR_ESTADO"
    ANULAR = "ANULAR"
    DESACTIVAR = "DESACTIVAR"
    INICIAR_SESION = "INICIAR_SESION"
    SESION_FALLIDA = "SESION_FALLIDA"

    OPCIONES = [
        (CREAR, "Creación"),
        (MODIFICAR, "Cambio"),
        (CAMBIAR_ESTADO, "Cambio de estado"),
        (ANULAR, "Anulación"),
        (DESACTIVAR, "Desactivación"),
        (INICIAR_SESION, "Inicio de sesión"),
        (SESION_FALLIDA, "Inicio de sesión fallido"),
    ]


@dataclass(frozen=True)
class EventoDominio:
    """Los campos coinciden con las columnas de evento_auditoria (D07), pero este objeto no sabe
    nada de la base: la app de auditoría lo escucha y decide cómo guardarlo (RF44).

    Nunca lleva contraseñas ni claves, ni siquiera cifradas.
    """

    nombre: str  # «UsuarioCreado», «CatalogoModificado»…
    accion: str  # uno de Accion
    entidad: str  # tabla afectada, por ejemplo «usuario»
    entidad_id: int | None
    usuario_id: int | None = None  # quien hizo la operación; None si fue el sistema o no hay sesión
    codigo_entidad: str | None = None  # PED-, DES-, MAN-AAAA-NNNNN, la placa o la clave, si aplica
    valores_anteriores: dict | None = None
    valores_nuevos: dict | None = None
    motivo: str | None = None
    direccion_ip: str | None = None
    # Lo que `notificaciones` necesita para armar el aviso y no puede consultar (D08 §4.1): ids de
    # los implicados y textos cortos. La auditoría no lo guarda.
    para_avisar: dict | None = None
    se_audita: bool = True  # False si el evento no cambia ningún registro (una alerta por plazo)


Suscriptor = Callable[[EventoDominio], None]


class PublicadorEventos:
    """Los suscriptores se ejecutan dentro de la transacción del caso de uso: si uno falla, la
    operación entera se revierte. Así nunca queda un cambio sin su auditoría (CU-09.1 CA1.1)."""

    def __init__(self):
        self._suscriptores: list[Suscriptor] = []

    def suscribir(self, suscriptor: Suscriptor) -> None:
        self._suscriptores.append(suscriptor)

    def publicar(self, evento: EventoDominio) -> None:
        for suscriptor in self._suscriptores:
            suscriptor(evento)


# El que usan los servicios en producción. Las pruebas pasan uno propio.
publicador_global = PublicadorEventos()


def diferencias(antes: dict, despues: dict) -> tuple[dict, dict]:
    """Solo los campos que cambiaron, con su valor anterior y el nuevo (para la auditoría).

    Ejemplo: antes {'cargo': None, 'rol': 'OFICINA'}, después {'cargo': 'Jefe', 'rol': 'OFICINA'}
             → ({'cargo': None}, {'cargo': 'Jefe'}).
    """
    anteriores = {}
    nuevos = {}
    for campo, valor_nuevo in despues.items():
        if antes.get(campo) != valor_nuevo:
            anteriores[campo] = antes.get(campo)
            nuevos[campo] = valor_nuevo
    return anteriores, nuevos
