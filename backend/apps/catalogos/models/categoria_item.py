from django.db import models
from django.db.models.functions import Now

from .normalizar import Normalizar


class CategoriaItem(models.Model):
    """Categoría opcional de un ítem: herramientas, repuestos, EPP… (RF48, D03 §9.8)."""

    nombre = models.CharField(max_length=80, verbose_name="Nombre")
    activo = models.BooleanField(default=True, db_default=True, verbose_name="Activo")
    fecha_creacion = models.DateTimeField(db_default=Now(), verbose_name="Fecha de creación")

    class Meta:
        db_table = "categoria_item"
        verbose_name = "Categoría de ítem"
        verbose_name_plural = "Categorías de ítem"
        ordering = ["nombre"]
        constraints = [
            models.UniqueConstraint(Normalizar("nombre"), name="ux_categoria_item_nombre"),
        ]

    def __str__(self):
        return self.nombre
