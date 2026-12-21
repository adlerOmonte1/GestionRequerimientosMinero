from django.db import models
from django.db.models.functions import Now, Upper

from .chofer import Chofer
from .tipo_vehiculo import TipoVehiculo


class Vehiculo(models.Model):
    """Vehículo que traslada la carga, con su conductor habitual (RF27, CU-05.1, decisión B8).

    La placa es única y se guarda en mayúsculas, sin espacios ni guiones (CA1.2). Un vehículo que
    no es propio exige su propietario o empresa (CA1.3). La clase (menor o mayor) no se guarda:
    sale del tipo de vehículo (CA1.1).
    """

    PROPIO = "PROPIO"
    ALQUILADO = "ALQUILADO"
    TERCEROS = "TERCEROS"
    TITULARIDADES = [(PROPIO, "Propio"), (ALQUILADO, "Alquilado"), (TERCEROS, "De terceros")]

    placa = models.CharField(max_length=10, verbose_name="Placa")
    tipo_vehiculo = models.ForeignKey(
        TipoVehiculo,
        on_delete=models.PROTECT,
        db_index=False,  # el índice lleva el nombre del D07, en Meta
        related_name="vehiculos",
        verbose_name="Tipo de vehículo",
    )
    titularidad = models.CharField(max_length=10, choices=TITULARIDADES, verbose_name="Titularidad")
    propietario = models.CharField(
        max_length=120, null=True, blank=True, verbose_name="Propietario o empresa"
    )
    chofer_habitual = models.ForeignKey(
        Chofer,
        on_delete=models.PROTECT,
        db_index=False,
        related_name="vehiculos",
        verbose_name="Conductor habitual",
    )
    observacion = models.CharField(
        max_length=250, null=True, blank=True, verbose_name="Observación"
    )
    activo = models.BooleanField(default=True, db_default=True, verbose_name="Activo")
    fecha_creacion = models.DateTimeField(db_default=Now(), verbose_name="Fecha de creación")
    fecha_actualizacion = models.DateTimeField(
        null=True, blank=True, verbose_name="Última modificación"
    )

    class Meta:
        db_table = "vehiculo"
        verbose_name = "Vehículo"
        verbose_name_plural = "Vehículos"
        ordering = ["placa"]
        constraints = [
            models.UniqueConstraint(fields=["placa"], name="uq_vehiculo_placa"),
            models.CheckConstraint(
                condition=models.Q(placa=Upper("placa")), name="ck_vehiculo_placa"
            ),
            models.CheckConstraint(
                condition=models.Q(titularidad__in=["PROPIO", "ALQUILADO", "TERCEROS"]),
                name="ck_vehiculo_titularidad",
            ),
            models.CheckConstraint(
                condition=models.Q(titularidad="PROPIO") | models.Q(propietario__isnull=False),
                name="ck_vehiculo_01",
            ),
        ]
        indexes = [
            models.Index(fields=["tipo_vehiculo"], name="ix_vehiculo_tipo_vehiculo"),
            models.Index(fields=["chofer_habitual"], name="ix_vehiculo_chofer_habitual"),
        ]

    def __str__(self):
        return f"{self.placa} ({self.tipo_vehiculo.nombre})"

    @property
    def clase(self):
        return self.tipo_vehiculo.clase
