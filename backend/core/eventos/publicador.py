"""PublicadorEventos: reparte cada evento a quienes se suscribieron (Observer, D08 §3.2)."""

from collections.abc import Callable

from .evento_dominio import EventoDominio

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


# El que usan los casos de uso en producción. Las pruebas crean uno propio.
publicador_global = PublicadorEventos()
