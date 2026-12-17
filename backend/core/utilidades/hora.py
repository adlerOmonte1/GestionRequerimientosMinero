"""HoraLima: el reloj del sistema, en hora de Perú (CG7). Se inyecta para probar sin esperar."""

import datetime as dt

from django.utils import timezone


class HoraLima:
    def ahora(self) -> dt.datetime:
        """Fecha y hora actuales con zona horaria. Ejemplo: 2026-12-18 10:15 -05:00."""
        return timezone.localtime(timezone.now())
