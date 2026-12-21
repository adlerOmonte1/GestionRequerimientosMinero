from django.db import models
from django.db.models.functions import Now


class Chofer(models.Model):
    """Conductor de un vehículo (RF27). La tabla conserva el nombre del D06; en pantalla se
    muestra «conductor».

    El DNI y el teléfono son opcionales y son datos personales protegidos: la unidad minera no
    los ve (RNF13, módulo 8). Si se registra el DNI, no se repite.
    """

    nombres = models.CharField(max_length=80, verbose_name="Nombres")
    apellidos = models.CharField(max_length=80, verbose_name="Apellidos")
    dni = models.CharField(max_length=8, null=True, blank=True, verbose_name="DNI")
    telefono = models.CharField(max_length=15, null=True, blank=True, verbose_name="Teléfono")
    activo = models.BooleanField(default=True, db_default=True, verbose_name="Activo")
    fecha_creacion = models.DateTimeField(db_default=Now(), verbose_name="Fecha de creación")

    class Meta:
        db_table = "chofer"
        verbose_name = "Conductor"
        verbose_name_plural = "Conductores"
        ordering = ["apellidos", "nombres"]
        constraints = [
            models.CheckConstraint(
                condition=models.Q(dni__regex=r"^[0-9]{8}$"), name="ck_chofer_dni"
            ),
            models.UniqueConstraint(
                fields=["dni"], condition=models.Q(dni__isnull=False), name="ux_chofer_dni"
            ),
        ]

    def __str__(self):
        return f"{self.nombres} {self.apellidos}"

    @property
    def nombre_completo(self):
        return f"{self.nombres} {self.apellidos}".strip()
