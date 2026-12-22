from django.conf import settings
from django.db import models
from django.db.models.functions import Now

from .pedido_item import PedidoItem


class HistorialEstadoItem(models.Model):
    """Cada cambio de un ítem: de qué estado a cuál, por qué evento y quién (RF45, CU-02.7 CA7.3).
    De solo inserción: la base rechaza modificarlo o borrarlo (RNF12).

    `despacho_id` guarda el despacho que causó el cambio; su llave foránea llega con la tabla
    `despacho` (módulo 8).
    """

    pedido_item = models.ForeignKey(
        PedidoItem,
        on_delete=models.PROTECT,
        db_index=False,
        related_name="historial",
        verbose_name="Ítem",
    )
    estado_anterior = models.CharField(
        max_length=30, null=True, blank=True, verbose_name="Estado anterior"
    )
    estado_nuevo = models.CharField(
        max_length=30, choices=PedidoItem.ESTADOS, verbose_name="Estado"
    )
    evento = models.CharField(max_length=40, verbose_name="Evento")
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
    despacho_id = models.BigIntegerField(null=True, blank=True, verbose_name="Despacho")

    class Meta:
        db_table = "historial_estado_item"
        verbose_name = "Historial de estado del ítem"
        verbose_name_plural = "Historial de estados del ítem"
        ordering = ["fecha_hora", "id"]
        constraints = [
            models.CheckConstraint(
                condition=models.Q(
                    estado_nuevo__in=[
                        "REGISTRADO",
                        "EN_CONSULTA",
                        "POR_COMPRAR",
                        "EN_ALMACEN",
                        "POSTERGADO",
                        "DESPACHADO",
                        "RECIBIDO",
                        "RECIBIDO_CON_OBSERVACION",
                        "FALTANTE",
                        "NO_ENVIADO",
                        "ANULADO",
                    ]
                ),
                name="ck_historial_estado_item_estado_nuevo",
            ),
        ]
        indexes = [
            models.Index(fields=["pedido_item"], name="ix_historial_estado_item_pedido_item"),
            models.Index(fields=["usuario"], name="ix_historial_estado_item_usuario"),
            models.Index(fields=["despacho_id"], name="ix_historial_estado_item_despacho"),
            models.Index(fields=["pedido_item", "fecha_hora"], name="ix_historial_item_fecha"),
        ]

    def __str__(self):
        return f"{self.pedido_item_id}: {self.estado_nuevo}"
