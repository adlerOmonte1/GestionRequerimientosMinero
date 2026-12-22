"""`python manage.py generar_claves_vapid` · ADR-06. Una vez por entorno: se copian al `.env`."""

from base64 import urlsafe_b64encode

from cryptography.hazmat.primitives.serialization import Encoding, PublicFormat
from django.core.management.base import BaseCommand
from py_vapid import Vapid01


def _escribir_en_base64(contenido: bytes) -> str:
    """Base64 para direcciones, sin el relleno '=' que el navegador no admite."""
    return urlsafe_b64encode(contenido).decode("ascii").rstrip("=")


class Command(BaseCommand):
    help = "Muestra un par de claves VAPID nuevo para el .env. No guarda nada."

    def handle(self, *args, **options):
        claves = Vapid01()
        claves.generate_keys()
        publica = claves.public_key.public_bytes(Encoding.X962, PublicFormat.UncompressedPoint)
        privada = claves.private_key.private_numbers().private_value.to_bytes(32, "big")
        self.stdout.write(f"VAPID_PUBLIC_KEY={_escribir_en_base64(publica)}")
        self.stdout.write(f"VAPID_PRIVATE_KEY={_escribir_en_base64(privada)}")
        self.stdout.write("VAPID_SUBJECT=mailto:administrador@su-dominio.pe")
