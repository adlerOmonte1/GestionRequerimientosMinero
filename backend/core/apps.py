from django.apps import AppConfig


class CoreConfig(AppConfig):
    name = "core"
    verbose_name = "Núcleo"

    def ready(self):
        from core.permisos import esquema  # noqa: F401 (registra la autenticación en OpenAPI)
