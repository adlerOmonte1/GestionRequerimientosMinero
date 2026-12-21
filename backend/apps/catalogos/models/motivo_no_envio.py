from django.db import models
from django.db.models.functions import Now

from .normalizar import Normalizar


class MotivoNoEnvio(models.Model):
    """Motivo con el que la Oficina decide «No enviar» un ítem (RF48, RN09, D03 §9.8)."""

    nombre = models.CharField(max_length=80, verbose_name="Nombre")
    orden = models.SmallIntegerField(default=0, db_default=0, verbose_name="Orden")
    activo = models.BooleanField(default=True, db_default=True, verbose_name="Activo")
    fecha_creacion = models.DateTimeField(db_default=Now(), verbose_name="Fecha de creación")

    class Meta:
        db_table = "motivo_no_envio"
        verbose_name = "Motivo de no envío"
        verbose_name_plural = "Motivos de no envío"
        ordering = ["orden", "nombre"]
        constraints = [
            models.UniqueConstraint(Normalizar("nombre"), name="ux_motivo_no_envio_nombre"),
        ]

    def __str__(self):
        return self.nombre
