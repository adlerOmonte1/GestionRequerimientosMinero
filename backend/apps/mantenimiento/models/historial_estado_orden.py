from django.conf import settings
from django.db import models
from django.db.models.functions import Now
from django.db.models.lookups import LessThanOrEqual

from .orden_mantenimiento import OrdenMantenimiento


class HistorialEstadoOrden(models.Model):
    """La línea de tiempo de la orden (CU-07.2 CA2.5): de qué estado a cuál, quién lo registró,
    quién lo trasladó, entregó o recogió (CU-07.3) y en qué taller. De solo inserción: la base
    rechaza modificarlo o borrarlo (RNF12).

    `despacho_id` guarda el despacho que causó el cambio; su llave foránea llega con la tabla
    `despacho` (módulo 8).
    """

    orden_mantenimiento = models.ForeignKey(
        OrdenMantenimiento,
        on_delete=models.PROTECT,
        db_index=False,
        related_name="historial",
        verbose_name="Orden",
    )
    estado_anterior = models.CharField(
        max_length=25, null=True, blank=True, verbose_name="Estado anterior"
    )
    estado_nuevo = models.CharField(
        max_length=25, choices=OrdenMantenimiento.ESTADOS, verbose_name="Estado"
    )
    evento = models.CharField(max_length=40, verbose_name="Evento")
    comentario = models.TextField(null=True, blank=True, verbose_name="Comentario")
    fecha_hora = models.DateTimeField(db_default=Now(), verbose_name="Fecha y hora")
    usuario = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        db_index=False,
        related_name="+",
        verbose_name="Registrado por",
    )
    usuario_responsable = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        db_index=False,
        related_name="+",
        verbose_name="Responsable",
    )
    responsable_tercero = models.CharField(
        max_length=120, null=True, blank=True, verbose_name="Responsable externo"
    )
    despacho_id = models.BigIntegerField(null=True, blank=True, verbose_name="Despacho")
    taller_externo = models.ForeignKey(
        "catalogos.TallerExterno",
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        db_index=False,
        related_name="+",
        verbose_name="Taller",
    )

    class Meta:
        db_table = "historial_estado_orden"
        verbose_name = "Historial de estado de la orden"
        verbose_name_plural = "Historial de estados de la orden"
        ordering = ["fecha_hora", "id"]
        constraints = [
            models.CheckConstraint(
                condition=models.Q(
                    estado_nuevo__in=[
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
                name="ck_historial_estado_orden_estado_nuevo",
            ),
            models.CheckConstraint(
                # num_nonnulls(usuario_responsable_id, responsable_tercero) <= 1, como el D07
                condition=LessThanOrEqual(
                    models.Func(
                        models.F("usuario_responsable_id"),
                        models.F("responsable_tercero"),
                        function="num_nonnulls",
                        output_field=models.IntegerField(),
                    ),
                    1,
                ),
                name="ck_historial_estado_orden_01",
            ),
        ]
        indexes = [
            models.Index(
                fields=["orden_mantenimiento"], name="ix_historial_estado_orden_orden_mantenimiento"
            ),
            models.Index(fields=["usuario"], name="ix_historial_estado_orden_usuario"),
            models.Index(
                fields=["usuario_responsable"], name="ix_historial_estado_orden_usuario_responsable"
            ),
            models.Index(fields=["despacho_id"], name="ix_historial_estado_orden_despacho"),
            models.Index(
                fields=["taller_externo"], name="ix_historial_estado_orden_taller_externo"
            ),
            models.Index(
                fields=["orden_mantenimiento", "fecha_hora"], name="ix_historial_orden_fecha"
            ),
        ]

    def __str__(self):
        return f"{self.orden_mantenimiento_id}: {self.estado_nuevo}"
