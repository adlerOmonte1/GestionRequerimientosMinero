"""`python manage.py reintentar_push` · HU08 CA1.1 · D06 §12.1. Lo corre cron cada 5 minutos."""

from django.core.management.base import BaseCommand

from apps.notificaciones.services.push import reintentar_envios


class Command(BaseCommand):
    help = "Vuelve a enviar los avisos cuyo Web Push falló, hasta tres veces."

    def handle(self, *args, **options):
        reintentados = reintentar_envios()
        self.stdout.write(f"Avisos reintentados: {reintentados}")
