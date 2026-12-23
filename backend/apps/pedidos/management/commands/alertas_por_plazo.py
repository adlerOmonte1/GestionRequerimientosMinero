"""`python manage.py alertas_por_plazo` · HU08 CA3.1, CA3.2 · RF43. Lo corre cron cada 5 minutos."""

from django.core.management.base import BaseCommand

from apps.pedidos.services.alertas import alertar_pedidos_atrasados


class Command(BaseCommand):
    help = "Alerta a la oficina por los pedidos sin leer o con ítems sin decisión fuera de plazo."

    def handle(self, *args, **options):
        atrasados = alertar_pedidos_atrasados()
        self.stdout.write(f"Pedidos fuera de plazo: {atrasados}")
