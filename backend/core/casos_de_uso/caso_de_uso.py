"""CasoDeUso: la plantilla de toda operación que escribe datos (Template Method, D08 §3.2)."""

from abc import ABC, abstractmethod

from django.db import transaction

from core.eventos import EventoDominio, PublicadorEventos, publicador_global
from core.utilidades.hora import HoraLima


class CasoDeUso(ABC):
    """`ejecutar()` abre una transacción y llama, en orden:

    1. validar()               datos obligatorios y reglas que no dependen de lo guardado
    2. aplicar()               la regla de negocio y el guardado; devuelve el resultado
    3. eventos(resultado)      lo que se avisa; los suscriptores escriben dentro de la transacción
    4. despues_de_confirmar()  lo que solo ocurre si se confirma la transacción (el push)

    Si cualquier paso lanza un error, nada se guarda y no se publica nada.
    """

    def __init__(
        self,
        actor,
        datos,
        *,
        direccion_ip: str | None = None,
        publicador: PublicadorEventos | None = None,
        reloj: HoraLima | None = None,
    ):
        self.actor = actor  # el usuario que hace la operación; None si aún no inició sesión
        self.datos = datos
        self.direccion_ip = direccion_ip
        self.publicador = publicador or publicador_global
        self.reloj = reloj or HoraLima()

    def ejecutar(self):
        with transaction.atomic():
            self.validar()
            resultado = self.aplicar()
            for evento in self.eventos(resultado):
                self.publicador.publicar(evento)
            transaction.on_commit(lambda: self.despues_de_confirmar(resultado))
        return resultado

    def validar(self) -> None:  # noqa: B027 (gancho opcional de la plantilla)
        """Por defecto no valida nada."""

    @abstractmethod
    def aplicar(self):
        """La regla de negocio. Devuelve el resultado que recibe quien llamó."""

    def eventos(self, resultado) -> list[EventoDominio]:
        return []

    def despues_de_confirmar(self, resultado) -> None:  # noqa: B027 (gancho opcional de la plantilla)
        """Por defecto no hace nada."""
