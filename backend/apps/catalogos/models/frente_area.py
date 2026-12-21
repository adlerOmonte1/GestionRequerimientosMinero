from django.db import models
from django.db.models.functions import Now

from .normalizar import Normalizar


class FrenteArea(models.Model):
    """Frente o área de la unidad minera de la que sale un pedido (RF48, D03 §9.1)."""

    nombre = models.CharField(max_length=80, verbose_name="Nombre")
    activo = models.BooleanField(default=True, db_default=True, verbose_name="Activo")
    fecha_creacion = models.DateTimeField(db_default=Now(), verbose_name="Fecha de creación")

    class Meta:
        db_table = "frente_area"
        verbose_name = "Frente o área"
        verbose_name_plural = "Frentes o áreas"
        ordering = ["nombre"]
        constraints = [
            models.UniqueConstraint(Normalizar("nombre"), name="ux_frente_area_nombre"),
        ]

    def __str__(self):
        return self.nombre
