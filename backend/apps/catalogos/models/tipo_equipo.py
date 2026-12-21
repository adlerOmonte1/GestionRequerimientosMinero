from django.db import models
from django.db.models.functions import Now

from .normalizar import Normalizar


class TipoEquipo(models.Model):
    """Tipo de equipo que se reporta en mantenimiento: bomba, compresora, motor… (RF48)."""

    nombre = models.CharField(max_length=60, verbose_name="Nombre")
    activo = models.BooleanField(default=True, db_default=True, verbose_name="Activo")
    fecha_creacion = models.DateTimeField(db_default=Now(), verbose_name="Fecha de creación")

    class Meta:
        db_table = "tipo_equipo"
        verbose_name = "Tipo de equipo"
        verbose_name_plural = "Tipos de equipo"
        ordering = ["nombre"]
        constraints = [
            models.UniqueConstraint(Normalizar("nombre"), name="ux_tipo_equipo_nombre"),
        ]

    def __str__(self):
        return self.nombre
