from django.conf import settings
from django.db import models
from django.db.models.lookups import Exact, LessThanOrEqual

from .despacho import Despacho


class DespachoDetalle(models.Model):
    """Lo que viaja: un ítem o un equipo por fila, con lo que se envió y cómo llegó (RF25, RF29,
    RF36). Un equipo se identifica por su orden de mantenimiento y siempre es uno solo."""

    PENDIENTE = "PENDIENTE"
    CONFORME = "CONFORME"
    FALTANTE = "FALTANTE"
    DANADO = "DANADO"
    DIFERENTE = "DIFERENTE"
    ESTADOS_DE_RECEPCION = [
        (PENDIENTE, "Pendiente"),
        (CONFORME, "Conforme"),
        (FALTANTE, "Faltante"),
        (DANADO, "Dañado"),
        (DIFERENTE, "Diferente"),
    ]
    CON_OBSERVACION = (DANADO, DIFERENTE)

    despacho = models.ForeignKey(
        Despacho,
        on_delete=models.PROTECT,
        db_index=False,
        related_name="detalles",
        verbose_name="Despacho",
    )
    pedido_item = models.ForeignKey(
        "pedidos.PedidoItem",
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        db_index=False,
        related_name="envios",
        verbose_name="Ítem",
    )
    orden_mantenimiento = models.ForeignKey(
        "mantenimiento.OrdenMantenimiento",
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        db_index=False,
        related_name="envios",
        verbose_name="Orden del equipo",
    )
    cantidad_enviada = models.DecimalField(
        max_digits=12, decimal_places=3, default=1, db_default=1, verbose_name="Enviada"
    )
    cantidad_recibida = models.DecimalField(
        max_digits=12, decimal_places=3, null=True, blank=True, verbose_name="Recibida"
    )
    estado_recepcion = models.CharField(
        max_length=12,
        choices=ESTADOS_DE_RECEPCION,
        default=PENDIENTE,
        db_default=PENDIENTE,
        verbose_name="Cómo llegó",
    )
    comentario_recepcion = models.TextField(null=True, blank=True, verbose_name="Comentario")
    fecha_recepcion = models.DateTimeField(null=True, blank=True, verbose_name="Recibido el")
    usuario_recepcion = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        db_index=False,
        related_name="+",
        verbose_name="Recibido por",
    )

    class Meta:
        db_table = "despacho_detalle"
        verbose_name = "Detalle del despacho"
        verbose_name_plural = "Detalles del despacho"
        ordering = ["id"]
        constraints = [
            models.CheckConstraint(
                condition=models.Q(cantidad_enviada__gt=0),
                name="ck_despacho_detalle_cantidad_enviada",
            ),
            models.CheckConstraint(
                condition=models.Q(cantidad_recibida__gte=0),
                name="ck_despacho_detalle_cantidad_recibida",
            ),
            models.CheckConstraint(
                condition=models.Q(
                    estado_recepcion__in=[
                        "PENDIENTE",
                        "CONFORME",
                        "FALTANTE",
                        "DANADO",
                        "DIFERENTE",
                    ]
                ),
                name="ck_despacho_detalle_estado_recepcion",
            ),
            models.UniqueConstraint(
                fields=["despacho", "pedido_item"],
                name="uq_despacho_detalle_despacho_pedido_item",
            ),
            models.UniqueConstraint(
                fields=["despacho", "orden_mantenimiento"],
                name="uq_despacho_detalle_despacho_orden_mantenimiento",
            ),
            models.CheckConstraint(
                # num_nonnulls(pedido_item_id, orden_mantenimiento_id) = 1
                condition=Exact(
                    models.Func(
                        models.F("pedido_item_id"),
                        models.F("orden_mantenimiento_id"),
                        function="num_nonnulls",
                        output_field=models.IntegerField(),
                    ),
                    1,
                ),
                name="ck_despacho_detalle_01",
            ),
            models.CheckConstraint(
                condition=models.Q(cantidad_recibida__isnull=True)
                | LessThanOrEqual(models.F("cantidad_recibida"), models.F("cantidad_enviada")),
                name="ck_despacho_detalle_02",
            ),
            models.CheckConstraint(
                condition=~models.Q(estado_recepcion__in=["DANADO", "DIFERENTE"])
                | models.Q(comentario_recepcion__isnull=False),
                name="ck_despacho_detalle_03",
            ),
            models.CheckConstraint(
                # (estado_recepcion = 'PENDIENTE') = (fecha_recepcion IS NULL)
                condition=Exact(
                    models.ExpressionWrapper(
                        models.Q(estado_recepcion="PENDIENTE"), output_field=models.BooleanField()
                    ),
                    models.ExpressionWrapper(
                        models.Q(fecha_recepcion__isnull=True), output_field=models.BooleanField()
                    ),
                ),
                name="ck_despacho_detalle_04",
            ),
            models.CheckConstraint(
                condition=Exact(
                    models.ExpressionWrapper(
                        models.Q(fecha_recepcion__isnull=True), output_field=models.BooleanField()
                    ),
                    models.ExpressionWrapper(
                        models.Q(usuario_recepcion__isnull=True),
                        output_field=models.BooleanField(),
                    ),
                ),
                name="ck_despacho_detalle_05",
            ),
            models.CheckConstraint(
                condition=models.Q(orden_mantenimiento__isnull=True) | models.Q(cantidad_enviada=1),
                name="ck_despacho_detalle_06",
            ),
        ]
        indexes = [
            models.Index(fields=["pedido_item"], name="ix_despacho_detalle_pedido_item"),
            models.Index(
                fields=["orden_mantenimiento"], name="ix_despacho_detalle_orden_mantenimiento"
            ),
            models.Index(
                fields=["usuario_recepcion"], name="ix_despacho_detalle_usuario_recepcion"
            ),
            models.Index(
                fields=["despacho"],
                condition=models.Q(estado_recepcion="PENDIENTE"),
                name="ix_despacho_detalle_pendiente",
            ),
        ]

    def __str__(self):
        return f"{self.despacho_id}: {self.pedido_item_id or self.orden_mantenimiento_id}"
