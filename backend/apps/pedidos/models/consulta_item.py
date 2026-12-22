from django.conf import settings
from django.db import models
from django.db.models.functions import Length, Now, Trim
from django.db.models.lookups import GreaterThan

from .pedido_item import PedidoItem


class ConsultaItem(models.Model):
    """Pregunta de la oficina sobre un ítem y la respuesta de la unidad minera (RF12, CU-02.7).

    La pregunta la crea la oficina al decidir «Consultar» (módulo 5); aquí se responde. Hay como
    mucho una pregunta sin responder por ítem.
    """

    pedido_item = models.ForeignKey(
        PedidoItem,
        on_delete=models.PROTECT,
        db_index=False,
        related_name="consultas",
        verbose_name="Ítem",
    )
    pregunta = models.TextField(verbose_name="Pregunta")
    usuario_pregunta = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        db_index=False,
        related_name="+",
        verbose_name="Preguntó",
    )
    fecha_pregunta = models.DateTimeField(db_default=Now(), verbose_name="Fecha de la pregunta")
    respuesta = models.TextField(null=True, blank=True, verbose_name="Respuesta")
    usuario_respuesta = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        db_index=False,
        related_name="+",
        verbose_name="Respondió",
    )
    fecha_respuesta = models.DateTimeField(
        null=True, blank=True, verbose_name="Fecha de la respuesta"
    )

    class Meta:
        db_table = "consulta_item"
        verbose_name = "Consulta de un ítem"
        verbose_name_plural = "Consultas de ítems"
        ordering = ["fecha_pregunta", "id"]
        constraints = [
            models.CheckConstraint(
                condition=models.Q(
                    respuesta__isnull=True,
                    fecha_respuesta__isnull=True,
                    usuario_respuesta__isnull=True,
                )
                | models.Q(
                    respuesta__isnull=False,
                    fecha_respuesta__isnull=False,
                    usuario_respuesta__isnull=False,
                ),
                name="ck_consulta_item_01",
            ),
            models.CheckConstraint(
                condition=models.Q(respuesta__isnull=True)
                | models.Q(GreaterThan(Length(Trim("respuesta")), 0)),
                name="ck_consulta_item_02",
            ),
            models.UniqueConstraint(
                fields=["pedido_item"],
                condition=models.Q(respuesta__isnull=True),
                name="ux_consulta_abierta",
            ),
        ]
        indexes = [
            models.Index(fields=["pedido_item"], name="ix_consulta_item_pedido_item"),
            models.Index(fields=["usuario_pregunta"], name="ix_consulta_item_usuario_pregunta"),
            models.Index(fields=["usuario_respuesta"], name="ix_consulta_item_usuario_respuesta"),
        ]

    def __str__(self):
        return self.pregunta
