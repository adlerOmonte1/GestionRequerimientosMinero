"""El reloj del sistema, en hora de Perú (CG7). Se inyecta para probar sin esperar."""

import datetime as dt
from typing import Protocol

from django.utils import timezone


class Reloj(Protocol):
    """Lo que un servicio necesita de un reloj. `hora_lima` es el real; las pruebas usan uno que se
    mueve a mano.
    """

    def ahora(self) -> dt.datetime: ...


class HoraLima:
    def ahora(self) -> dt.datetime:
        """Fecha y hora actuales con zona horaria. Ejemplo: 2026-12-18 10:15 -05:00."""
        return timezone.localtime(timezone.now())


hora_lima = HoraLima()
