from django.db import models
from django.db.models.functions import Now

from .normalizar import Normalizar


class TallerExterno(models.Model):
    """Taller al que se lleva un equipo a reparar (RF37, CU-07.5). El nombre no se repite."""

    nombre = models.CharField(max_length=120, verbose_name="Nombre")
    telefono = models.CharField(max_length=20, null=True, blank=True, verbose_name="Teléfono")
    direccion = models.CharField(max_length=200, null=True, blank=True, verbose_name="Dirección")
    activo = models.BooleanField(default=True, db_default=True, verbose_name="Activo")
    fecha_creacion = models.DateTimeField(db_default=Now(), verbose_name="Fecha de creación")

    class Meta:
        db_table = "taller_externo"
        verbose_name = "Taller externo"
        verbose_name_plural = "Talleres externos"
        ordering = ["nombre"]
        constraints = [
            models.UniqueConstraint(Normalizar("nombre"), name="ux_taller_externo_nombre"),
        ]

    def __str__(self):
        return self.nombre
