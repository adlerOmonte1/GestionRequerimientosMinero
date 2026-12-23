from django.conf import settings
from django.db import models
from django.db.models.functions import Now
from django.db.models.lookups import Exact, IsNull


class Despacho(models.Model):
    """Guía de despacho: un viaje entre la oficina y la unidad minera (RF24 a RF28, RF54).

    El estado solo lo cambian los servicios, con las transiciones de `services/estados.py`
    (D03 §8.4). Se anula, no se borra, y su código no se reutiliza (CA5.3).
    """

    HACIA_MINA = "HACIA_MINA"
    HACIA_OFICINA = "HACIA_OFICINA"
    SENTIDOS = [(HACIA_MINA, "Hacia la unidad minera"), (HACIA_OFICINA, "Hacia la oficina")]

    EN_TRANSITO = "EN_TRANSITO"
    RECIBIDO = "RECIBIDO"
    ANULADO = "ANULADO"
    ESTADOS = [(EN_TRANSITO, "En tránsito"), (RECIBIDO, "Recibido"), (ANULADO, "Anulado")]

    codigo = models.CharField(max_length=15, verbose_name="Código")
    sentido = models.CharField(max_length=15, choices=SENTIDOS, verbose_name="Sentido")
    estado = models.CharField(
        max_length=15,
        choices=ESTADOS,
        default=EN_TRANSITO,
        db_default=EN_TRANSITO,
        verbose_name="Estado",
    )
    vehiculo = models.ForeignKey(
        "catalogos.Vehiculo",
        on_delete=models.PROTECT,
        db_index=False,
        related_name="despachos",
        verbose_name="Vehículo",
    )
    chofer = models.ForeignKey(
        "catalogos.Chofer",
        on_delete=models.PROTECT,
        db_index=False,
        related_name="despachos",
        verbose_name="Conductor",
    )
    fecha_hora_salida = models.DateTimeField(verbose_name="Salida")
    fecha_hora_llegada = models.DateTimeField(null=True, blank=True, verbose_name="Llegada")
    numero_bultos = models.SmallIntegerField(null=True, blank=True, verbose_name="Bultos")
    observacion = models.TextField(null=True, blank=True, verbose_name="Observación")
    motivo_sin_carga = models.CharField(
        max_length=200, null=True, blank=True, verbose_name="Motivo del viaje sin carga"
    )
    motivo_anulacion = models.TextField(null=True, blank=True, verbose_name="Motivo de anulación")
    fecha_anulacion = models.DateTimeField(null=True, blank=True, verbose_name="Fecha de anulación")
    usuario_anulacion = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        db_index=False,
        related_name="+",
        verbose_name="Anulado por",
    )
    fecha_registro = models.DateTimeField(db_default=Now(), verbose_name="Fecha de registro")
    usuario_registro = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        db_index=False,
        related_name="+",
        verbose_name="Registrado por",
    )
    version = models.IntegerField(default=1, db_default=1, verbose_name="Versión")

    class Meta:
        db_table = "despacho"
        verbose_name = "Despacho"
        verbose_name_plural = "Despachos"
        ordering = ["-fecha_hora_salida", "-id"]
        constraints = [
            models.UniqueConstraint(fields=["codigo"], name="uq_despacho_codigo"),
            models.CheckConstraint(
                condition=models.Q(codigo__regex=r"^DES-[0-9]{4}-[0-9]{5}$"),
                name="ck_despacho_codigo",
            ),
            models.CheckConstraint(
                condition=models.Q(sentido__in=["HACIA_MINA", "HACIA_OFICINA"]),
                name="ck_despacho_sentido",
            ),
            models.CheckConstraint(
                condition=models.Q(estado__in=["EN_TRANSITO", "RECIBIDO", "ANULADO"]),
                name="ck_despacho_estado",
            ),
            models.CheckConstraint(
                condition=models.Q(numero_bultos__gte=0), name="ck_despacho_numero_bultos"
            ),
            models.CheckConstraint(condition=models.Q(version__gt=0), name="ck_despacho_version"),
            models.CheckConstraint(
                # (estado = 'ANULADO') = (fecha_anulacion IS NOT NULL)
                condition=Exact(
                    models.ExpressionWrapper(
                        models.Q(estado="ANULADO"), output_field=models.BooleanField()
                    ),
                    models.ExpressionWrapper(
                        models.Q(fecha_anulacion__isnull=False), output_field=models.BooleanField()
                    ),
                ),
                name="ck_despacho_01",
            ),
            models.CheckConstraint(
                condition=IsNull(models.F("fecha_anulacion"), True)
                | models.Q(motivo_anulacion__isnull=False, usuario_anulacion__isnull=False),
                name="ck_despacho_02",
            ),
            models.CheckConstraint(
                condition=~models.Q(estado="RECIBIDO") | models.Q(fecha_hora_llegada__isnull=False),
                name="ck_despacho_03",
            ),
        ]
        indexes = [
            models.Index(fields=["vehiculo"], name="ix_despacho_vehiculo"),
            models.Index(fields=["chofer"], name="ix_despacho_chofer"),
            models.Index(fields=["usuario_anulacion"], name="ix_despacho_usuario_anulacion"),
            models.Index(fields=["usuario_registro"], name="ix_despacho_usuario_registro"),
            models.Index(
                fields=["vehiculo", "-fecha_hora_salida"], name="ix_despacho_vehiculo_salida"
            ),
            models.Index(fields=["estado", "-fecha_hora_salida"], name="ix_despacho_estado"),
        ]

    def __str__(self):
        return self.codigo

    @property
    def sede_que_recibe(self) -> str:
        """El perfil que confirma la llegada: la mina si va a la mina, si no la oficina."""
        return "UNIDAD_MINERA" if self.sentido == self.HACIA_MINA else "OFICINA"
