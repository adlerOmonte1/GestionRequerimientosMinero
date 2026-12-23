from django.conf import settings
from django.db import models
from django.db.models.functions import Cast, Now
from django.db.models.lookups import Exact, In, IsNull

from .equipo import Equipo

# El día en Lima en que se reportó, como lo escribe el D07 en ck_orden_mantenimiento_03.
DIA_DEL_REPORTE_EN_LIMA = Cast(
    models.Func(
        models.F("fecha_reporte"),
        template="%(expressions)s AT TIME ZONE 'America/Lima'",
        output_field=models.DateTimeField(),
    ),
    output_field=models.DateField(),
)


class OrdenMantenimiento(models.Model):
    """Seguimiento de una falla, desde el reporte hasta que el equipo vuelve a operar o se da de
    baja (RF32 a RF38, CU-07.1). El estado solo lo cambian los servicios, con las transiciones de
    `services/estados.py` (D03 §8.2). Un equipo tiene una sola orden abierta (RN26)."""

    REPORTADO = "REPORTADO"
    EN_TRASLADO_A_OFICINA = "EN_TRASLADO_A_OFICINA"
    EN_OFICINA = "EN_OFICINA"
    EN_TALLER = "EN_TALLER"
    EN_ALMACEN = "EN_ALMACEN"
    EN_TRASLADO_A_MINA = "EN_TRASLADO_A_MINA"
    EN_OPERACION = "EN_OPERACION"
    DADO_DE_BAJA = "DADO_DE_BAJA"
    ESTADOS = [
        (REPORTADO, "Reportado"),
        (EN_TRASLADO_A_OFICINA, "En traslado a la oficina"),
        (EN_OFICINA, "En oficina"),
        (EN_TALLER, "En taller"),
        (EN_ALMACEN, "En almacén"),
        (EN_TRASLADO_A_MINA, "En traslado a la unidad minera"),
        (EN_OPERACION, "En operación"),
        (DADO_DE_BAJA, "Dado de baja"),
    ]
    ESTADOS_CERRADOS = (EN_OPERACION, DADO_DE_BAJA)

    codigo = models.CharField(max_length=15, verbose_name="Código")
    equipo = models.ForeignKey(
        Equipo,
        on_delete=models.PROTECT,
        db_index=False,
        related_name="ordenes",
        verbose_name="Equipo",
    )
    estado = models.CharField(
        max_length=25,
        choices=ESTADOS,
        default=REPORTADO,
        db_default=REPORTADO,
        verbose_name="Estado",
    )
    falla_observada = models.TextField(verbose_name="Falla observada")
    posible_causa = models.CharField(
        max_length=250, null=True, blank=True, verbose_name="Causa probable"
    )
    fecha_falla = models.DateField(verbose_name="Fecha de la falla")
    detiene_operacion = models.BooleanField(verbose_name="Detiene la operación")
    foto = models.FileField(
        upload_to="fotos/ordenes/%Y/%m",
        max_length=255,
        null=True,
        blank=True,
        verbose_name="Foto",
    )
    taller_externo = models.ForeignKey(
        "catalogos.TallerExterno",
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        db_index=False,
        related_name="+",
        verbose_name="Taller",
    )
    comentario_recojo = models.TextField(
        null=True, blank=True, verbose_name="Comentario del recojo"
    )
    fecha_reporte = models.DateTimeField(db_default=Now(), verbose_name="Fecha del reporte")
    fecha_cierre = models.DateTimeField(null=True, blank=True, verbose_name="Fecha de cierre")
    usuario_reporta = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        db_index=False,
        related_name="+",
        verbose_name="Reportado por",
    )
    version = models.IntegerField(default=1, db_default=1, verbose_name="Versión")

    class Meta:
        db_table = "orden_mantenimiento"
        verbose_name = "Orden de mantenimiento"
        verbose_name_plural = "Órdenes de mantenimiento"
        ordering = ["-fecha_reporte", "-id"]
        constraints = [
            models.UniqueConstraint(fields=["codigo"], name="uq_orden_mantenimiento_codigo"),
            models.CheckConstraint(
                condition=models.Q(codigo__regex=r"^MAN-[0-9]{4}-[0-9]{5}$"),
                name="ck_orden_mantenimiento_codigo",
            ),
            models.CheckConstraint(
                condition=models.Q(
                    estado__in=[
                        "REPORTADO",
                        "EN_TRASLADO_A_OFICINA",
                        "EN_OFICINA",
                        "EN_TALLER",
                        "EN_ALMACEN",
                        "EN_TRASLADO_A_MINA",
                        "EN_OPERACION",
                        "DADO_DE_BAJA",
                    ]
                ),
                name="ck_orden_mantenimiento_estado",
            ),
            models.CheckConstraint(
                condition=models.Q(version__gt=0), name="ck_orden_mantenimiento_version"
            ),
            models.CheckConstraint(
                condition=~models.Q(estado="EN_TALLER") | models.Q(taller_externo__isnull=False),
                name="ck_orden_mantenimiento_01",
            ),
            models.CheckConstraint(
                # La orden tiene fecha de cierre si, y solo si, está en un estado final.
                condition=Exact(
                    In(models.F("estado"), ["EN_OPERACION", "DADO_DE_BAJA"]),
                    IsNull(models.F("fecha_cierre"), False),
                ),
                name="ck_orden_mantenimiento_02",
            ),
            models.CheckConstraint(
                condition=models.Q(fecha_falla__lte=DIA_DEL_REPORTE_EN_LIMA),
                name="ck_orden_mantenimiento_03",
            ),
            models.UniqueConstraint(
                fields=["equipo"],
                condition=~models.Q(estado__in=["EN_OPERACION", "DADO_DE_BAJA"]),
                name="ux_orden_abierta_por_equipo",
            ),
        ]
        indexes = [
            models.Index(fields=["equipo"], name="ix_orden_mantenimiento_equipo"),
            models.Index(fields=["taller_externo"], name="ix_orden_mantenimiento_taller_externo"),
            models.Index(fields=["usuario_reporta"], name="ix_orden_mantenimiento_usuario_reporta"),
            models.Index(fields=["estado", "-fecha_reporte"], name="ix_orden_estado"),
        ]

    def __str__(self):
        return self.codigo
