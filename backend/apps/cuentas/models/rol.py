from django.db import models


class Rol(models.Model):
    """Perfil de un usuario (RF02). Son exactamente tres y se cargan en la migración de datos:
    las historias y los permisos de todo el sistema están escritos sobre estos tres nombres.
    """

    UNIDAD_MINERA = "UNIDAD_MINERA"
    OFICINA = "OFICINA"
    ADMINISTRADOR = "ADMINISTRADOR"

    OPCIONES = [
        (UNIDAD_MINERA, "Personal de Unidad Minera"),
        (OFICINA, "Personal de Oficina"),
        (ADMINISTRADOR, "Administrador"),
    ]

    nombre = models.CharField(max_length=20, choices=OPCIONES, verbose_name="Nombre")

    class Meta:
        db_table = "rol"
        verbose_name = "Rol"
        verbose_name_plural = "Roles"
        ordering = ["id"]
        constraints = [
            models.UniqueConstraint(fields=["nombre"], name="uq_rol_nombre"),
            models.CheckConstraint(
                condition=models.Q(nombre__in=["UNIDAD_MINERA", "OFICINA", "ADMINISTRADOR"]),
                name="ck_rol_nombre",
            ),
        ]

    def __str__(self):
        return self.get_nombre_display()
