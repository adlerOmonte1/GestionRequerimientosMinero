from django.conf import settings
from django.db import models
from django.db.models.functions import Now
from django.db.models.lookups import Exact, IsNull

from apps.catalogos.models import Normalizar


class Equipo(models.Model):
    """Equipo de la unidad minera que puede fallar (RF32, CU-07.1 CA1.2): solo el tipo es
    obligatorio. Se da de baja con fecha y motivo (CU-07.6); nunca se borra (RN19)."""

    tipo_equipo = models.ForeignKey(
        "catalogos.TipoEquipo",
        on_delete=models.PROTECT,
        db_index=False,  # los índices llevan los nombres del D07, en Meta
        related_name="equipos",
        verbose_name="Tipo de equipo",
    )
    marca = models.CharField(max_length=60, null=True, blank=True, verbose_name="Marca")
    modelo = models.CharField(max_length=60, null=True, blank=True, verbose_name="Modelo")
    codigo_interno = models.CharField(
        max_length=30, null=True, blank=True, verbose_name="Código interno"
    )
    numero_serie = models.CharField(
        max_length=60, null=True, blank=True, verbose_name="Número de serie"
    )
    fecha_baja = models.DateTimeField(null=True, blank=True, verbose_name="Fecha de baja")
    motivo_baja = models.TextField(null=True, blank=True, verbose_name="Motivo de la baja")
    activo = models.BooleanField(default=True, db_default=True, verbose_name="Activo")
    fecha_creacion = models.DateTimeField(db_default=Now(), verbose_name="Fecha de creación")
    usuario_creacion = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        db_index=False,
        related_name="+",
        verbose_name="Registrado por",
    )

    class Meta:
        db_table = "equipo"
        verbose_name = "Equipo"
        verbose_name_plural = "Equipos"
        ordering = ["tipo_equipo__nombre", "marca", "codigo_interno", "id"]
        constraints = [
            models.UniqueConstraint(
                Normalizar("codigo_interno"),
                condition=models.Q(codigo_interno__isnull=False),
                name="ux_equipo_codigo_interno",
            ),
            models.UniqueConstraint(
                Normalizar("numero_serie"),
                condition=models.Q(numero_serie__isnull=False),
                name="ux_equipo_numero_serie",
            ),
            models.CheckConstraint(
                # (fecha_baja IS NULL) = (motivo_baja IS NULL), como el D07
                condition=Exact(
                    IsNull(models.F("fecha_baja"), True), IsNull(models.F("motivo_baja"), True)
                ),
                name="ck_equipo_01",
            ),
            models.CheckConstraint(
                condition=models.Q(fecha_baja__isnull=True) | models.Q(activo=False),
                name="ck_equipo_02",
            ),
        ]
        indexes = [
            models.Index(fields=["tipo_equipo"], name="ix_equipo_tipo_equipo"),
            models.Index(fields=["usuario_creacion"], name="ix_equipo_usuario_creacion"),
        ]

    def __str__(self):
        return self.nombre_visible

    @property
    def nombre_visible(self) -> str:
        """Cómo se le llama en pantalla. Ejemplo: 'Bomba Hidrostal B2C · BOM-01'."""
        partes = [self.tipo_equipo.nombre]
        if self.marca:
            partes.append(self.marca)
        if self.modelo:
            partes.append(self.modelo)
        nombre = " ".join(partes)
        if self.codigo_interno:
            return f"{nombre} · {self.codigo_interno}"
        return nombre
