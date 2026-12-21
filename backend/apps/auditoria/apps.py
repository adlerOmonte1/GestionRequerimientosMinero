from django.apps import AppConfig


class AuditoriaConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "apps.auditoria"
    verbose_name = "Auditoría"

    def ready(self):
        """Suscribe la auditoría a los eventos de todas las apps, sin que ellas la conozcan
        (Observer, D08 §3.2)."""
        from apps.auditoria.services.auditoria import guardar_evento
        from common.eventos import publicador_global

        publicador_global.suscribir(guardar_evento)
