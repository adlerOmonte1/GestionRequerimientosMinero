from django.apps import AppConfig


class NotificacionesConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "apps.notificaciones"
    verbose_name = "Notificaciones"

    def ready(self):
        """Suscribe los avisos a los eventos de todas las apps, sin que ellas lo sepan
        (Observer, D08 §3.2)."""
        from apps.notificaciones.services.avisos import crear_avisos
        from common.eventos import publicador_global

        publicador_global.suscribir(crear_avisos)
