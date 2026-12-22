"""`python manage.py reactivar_postergados` · HU04 CA6.3, RN10. Lo corre cron a las 00:05 de Lima
(D08 §11)."""

from django.core.management.base import BaseCommand

from apps.atencion.services.reevaluacion import reactivar_postergados


class Command(BaseCommand):
    help = "Devuelve a REGISTRADO los ítems postergados cuya fecha prevista llegó."

    def handle(self, *args, **options):
        reactivados = reactivar_postergados()
        self.stdout.write(f"Ítems reactivados: {reactivados}")
