from django.db import models
from django.db.models.functions import Now

from .normalizar import Normalizar


class TipoVehiculo(models.Model):
    """Tipo de vehículo con su clase (D03 §9.5 y §9.8): Camioneta y Otro son de clase menor;
    Volquete y Camión, de clase mayor. La clase del vehículo sale de aquí (CU-05.1 CA1.1)."""

    MENOR = "MENOR"
    MAYOR = "MAYOR"
    CLASES = [(MENOR, "Menor"), (MAYOR, "Mayor")]

    nombre = models.CharField(max_length=60, verbose_name="Nombre")
    clase = models.CharField(max_length=10, choices=CLASES, verbose_name="Clase")
    activo = models.BooleanField(default=True, db_default=True, verbose_name="Activo")
    fecha_creacion = models.DateTimeField(db_default=Now(), verbose_name="Fecha de creación")

    class Meta:
        db_table = "tipo_vehiculo"
        verbose_name = "Tipo de vehículo"
        verbose_name_plural = "Tipos de vehículo"
        ordering = ["nombre"]
        constraints = [
            models.UniqueConstraint(Normalizar("nombre"), name="ux_tipo_vehiculo_nombre"),
            models.CheckConstraint(
                condition=models.Q(clase__in=["MENOR", "MAYOR"]), name="ck_tipo_vehiculo_clase"
            ),
        ]

    def __str__(self):
        return f"{self.nombre} ({self.get_clase_display()})"
