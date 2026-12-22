from django.conf import settings
from django.db import models
from django.db.models.functions import Now

from .pedido import Pedido


class PedidoLectura(models.Model):
    """Quién de la oficina leyó un pedido y cuándo (RF15, RN20). Si alguien lo leyó, sus ítems ya
    no se editan (CU-02.5 CA5.2). El módulo 5 agrega «marcar como leído»; aquí la crea el pedido
    registrado por la oficina (CU-02.4 CA4.2)."""

    pedido = models.ForeignKey(
        Pedido,
        on_delete=models.PROTECT,
        db_index=False,
        related_name="lecturas",
        verbose_name="Pedido",
    )
    usuario = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        db_index=False,
        related_name="+",
        verbose_name="Leído por",
    )
    fecha_hora = models.DateTimeField(db_default=Now(), verbose_name="Fecha y hora")

    class Meta:
        db_table = "pedido_lectura"
        verbose_name = "Lectura de un pedido"
        verbose_name_plural = "Lecturas de pedidos"
        ordering = ["fecha_hora", "id"]
        constraints = [
            models.UniqueConstraint(
                fields=["pedido", "usuario"], name="uq_pedido_lectura_pedido_usuario"
            ),
        ]
        indexes = [models.Index(fields=["usuario"], name="ix_pedido_lectura_usuario")]

    def __str__(self):
        return f"{self.pedido_id} leído por {self.usuario_id}"
