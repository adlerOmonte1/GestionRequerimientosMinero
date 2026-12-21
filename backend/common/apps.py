from django.apps import AppConfig


class CommonConfig(AppConfig):
    name = "common"
    # El paquete se llamó `core`; conservar la etiqueta evita rehacer el historial de migraciones de
    # las bases que ya la aplicaron (django_migrations guarda la etiqueta, no la carpeta).
    label = "core"
    verbose_name = "Común"

    def ready(self):
        from common import permisos  # noqa: F401 (registra la autenticación en OpenAPI)
