"""PoliticaDeBloqueo: bloqueo temporal tras varios intentos fallidos (RNF22, CU-01.1 CA1.3)."""

import datetime as dt

from django.conf import settings


class PoliticaDeBloqueo:
    """Trabaja sobre los campos `intentos_fallidos` y `bloqueado_hasta` del usuario.

    Ejemplo con 5 intentos y 30 minutos: el quinto fallo, a las 10:00, bloquea hasta las 10:30.
    """

    def __init__(self, intentos_maximos: int, minutos_de_bloqueo: int):
        self.intentos_maximos = intentos_maximos
        self.minutos_de_bloqueo = minutos_de_bloqueo

    @classmethod
    def desde_configuracion(cls) -> "PoliticaDeBloqueo":
        # PENDIENTE: leer estos valores de parametro_sistema cuando exista (módulo 2 · catalogos).
        return cls(settings.INTENTOS_FALLIDOS_BLOQUEO, settings.BLOQUEO_DURACION_MIN)

    def esta_bloqueado(self, usuario, ahora: dt.datetime) -> bool:
        return usuario.bloqueado_hasta is not None and usuario.bloqueado_hasta > ahora

    def liberar_si_vencio(self, usuario, ahora: dt.datetime) -> None:
        """Pasado el plazo, la cuenta vuelve a empezar con cero intentos."""
        if usuario.bloqueado_hasta is not None and usuario.bloqueado_hasta <= ahora:
            usuario.bloqueado_hasta = None
            usuario.intentos_fallidos = 0

    def registrar_fallo(self, usuario, ahora: dt.datetime) -> None:
        usuario.intentos_fallidos += 1
        if usuario.intentos_fallidos >= self.intentos_maximos:
            usuario.bloqueado_hasta = ahora + dt.timedelta(minutes=self.minutos_de_bloqueo)

    def reiniciar(self, usuario) -> None:
        usuario.intentos_fallidos = 0
        usuario.bloqueado_hasta = None
