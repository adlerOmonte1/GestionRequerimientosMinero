from django.db import models
from django.db.models.functions import Now

from .normalizar import Normalizar


class UnidadMedida(models.Model):
    """Unidad en la que se pide un ítem: unidad, caja, kilogramo, galón… (RF48, D03 §9.8).

    El grupo ordena la lista del formulario. El nombre no se repite aunque cambien mayúsculas,
    tildes o espacios (CU-01.4 CA4.3). Nunca se borra: se desactiva (RN19).
    """

    CONTEO = "CONTEO"
    EMPAQUE = "EMPAQUE"
    PESO = "PESO"
    VOLUMEN = "VOLUMEN"
    LONGITUD_SUPERFICIE = "LONGITUD_SUPERFICIE"
    GRUPOS = [
        (CONTEO, "Conteo"),
        (EMPAQUE, "Empaque"),
        (PESO, "Peso"),
        (VOLUMEN, "Volumen"),
        (LONGITUD_SUPERFICIE, "Longitud y superficie"),
    ]

    nombre = models.CharField(max_length=40, verbose_name="Nombre")
    grupo = models.CharField(max_length=20, choices=GRUPOS, verbose_name="Grupo")
    orden = models.SmallIntegerField(default=0, db_default=0, verbose_name="Orden")
    activo = models.BooleanField(default=True, db_default=True, verbose_name="Activo")
    fecha_creacion = models.DateTimeField(db_default=Now(), verbose_name="Fecha de creación")

    class Meta:
        db_table = "unidad_medida"
        verbose_name = "Unidad de medida"
        verbose_name_plural = "Unidades de medida"
        ordering = ["orden", "nombre"]
        constraints = [
            models.UniqueConstraint(Normalizar("nombre"), name="ux_unidad_medida_nombre"),
            models.CheckConstraint(
                condition=models.Q(
                    grupo__in=["CONTEO", "EMPAQUE", "PESO", "VOLUMEN", "LONGITUD_SUPERFICIE"]
                ),
                name="ck_unidad_medida_grupo",
            ),
        ]

    def __str__(self):
        return self.nombre
