from django.conf import settings
from django.db import models
from django.db.models.functions import Now
from django.db.models.lookups import Exact, IsNull


class AsignacionItem(models.Model):
    """Quién compra o separa un ítem (RF17, RN05). Reasignar no borra: la fila vieja queda con su
    fecha de retiro y quién la retiró, así se sabe quién estuvo a cargo y cuándo (HU04 CA2.2).
    """

    pedido_item = models.ForeignKey(
        "pedidos.PedidoItem",
        on_delete=models.PROTECT,
        db_index=False,
        related_name="asignaciones",
        verbose_name="Ítem",
    )
    usuario_asignado = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        db_index=False,
        related_name="+",
        verbose_name="Responsable",
    )
    usuario_asigna = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        db_index=False,
        related_name="+",
        verbose_name="Asignado por",
    )
    fecha_asignacion = models.DateTimeField(db_default=Now(), verbose_name="Fecha de asignación")
    fecha_retiro = models.DateTimeField(null=True, blank=True, verbose_name="Fecha de retiro")
    usuario_retiro = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        db_index=False,
        related_name="+",
        verbose_name="Retirado por",
    )

    class Meta:
        db_table = "asignacion_item"
        verbose_name = "Asignación de ítem"
        verbose_name_plural = "Asignaciones de ítems"
        ordering = ["fecha_asignacion", "id"]
        constraints = [
            models.CheckConstraint(
                # (fecha_retiro IS NULL) = (usuario_retiro_id IS NULL), como en el D07
                condition=Exact(
                    IsNull(models.F("fecha_retiro"), True),
                    IsNull(models.F("usuario_retiro"), True),
                ),
                name="ck_asignacion_item_01",
            ),
            models.UniqueConstraint(
                fields=["pedido_item", "usuario_asignado"],
                condition=models.Q(fecha_retiro__isnull=True),
                name="ux_asignacion_vigente",
            ),
        ]
        indexes = [
            models.Index(fields=["pedido_item"], name="ix_asignacion_item_pedido_item"),
            models.Index(fields=["usuario_asignado"], name="ix_asignacion_item_usuario_asignado"),
            models.Index(fields=["usuario_asigna"], name="ix_asignacion_item_usuario_asigna"),
            models.Index(fields=["usuario_retiro"], name="ix_asignacion_item_usuario_retiro"),
        ]

    def __str__(self):
        return f"{self.pedido_item_id}: {self.usuario_asignado_id}"
