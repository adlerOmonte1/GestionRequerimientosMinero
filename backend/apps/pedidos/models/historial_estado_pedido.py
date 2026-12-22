from django.conf import settings
from django.db import models
from django.db.models.functions import Now

from .pedido import Pedido


class HistorialEstadoPedido(models.Model):
    """Cada estado por el que pasó un pedido, para su línea de tiempo (RF45, CU-09.2). De solo
    inserción: la base rechaza modificarlo o borrarlo (RNF12)."""

    pedido = models.ForeignKey(
        Pedido,
        on_delete=models.PROTECT,
        db_index=False,
        related_name="historial",
        verbose_name="Pedido",
    )
    estado_anterior = models.CharField(
        max_length=25, null=True, blank=True, verbose_name="Estado anterior"
    )
    estado_nuevo = models.CharField(max_length=25, choices=Pedido.ESTADOS, verbose_name="Estado")
    comentario = models.TextField(null=True, blank=True, verbose_name="Comentario")
    fecha_hora = models.DateTimeField(db_default=Now(), verbose_name="Fecha y hora")
    usuario = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        db_index=False,
        related_name="+",
        verbose_name="Usuario",
    )

    class Meta:
        db_table = "historial_estado_pedido"
        verbose_name = "Historial de estado del pedido"
        verbose_name_plural = "Historial de estados del pedido"
        ordering = ["fecha_hora", "id"]
        constraints = [
            models.CheckConstraint(
                condition=models.Q(
                    estado_nuevo__in=[
                        "ENVIADO",
                        "LEIDO",
                        "EN_ATENCION",
                        "DESPACHO_PARCIAL",
                        "DESPACHADO",
                        "RECIBIDO_CON_PENDIENTES",
                        "CERRADO",
                        "ANULADO",
                    ]
                ),
                name="ck_historial_estado_pedido_estado_nuevo",
            ),
        ]
        indexes = [
            models.Index(fields=["pedido"], name="ix_historial_estado_pedido_pedido"),
            models.Index(fields=["usuario"], name="ix_historial_estado_pedido_usuario"),
            models.Index(fields=["pedido", "fecha_hora"], name="ix_historial_pedido_fecha"),
        ]

    def __str__(self):
        return f"{self.pedido_id}: {self.estado_nuevo}"
