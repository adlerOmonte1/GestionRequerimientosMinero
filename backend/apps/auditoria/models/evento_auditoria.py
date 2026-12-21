from django.conf import settings
from django.db import models
from django.db.models.functions import Now

from common.eventos import Accion


class EventoAuditoria(models.Model):
    """Quién hizo qué y cuándo sobre cada registro (RF44, CU-09.1).

    Solo lo escribe `services/auditoria.py`, dentro de la transacción de la operación que describe.
    No se modifica ni se borra (RNF12): la base lo impide con permisos y con disparadores
    (migración 0001). `usuario` es nulo cuando fue el sistema o un intento sin sesión.
    `entidad_id` es 0 cuando no hay registro (un usuario que no existe, P-03).
    """

    fecha_hora = models.DateTimeField(db_default=Now(), verbose_name="Fecha y hora")
    usuario = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        db_index=False,  # el índice lleva el nombre del D07, en Meta
        related_name="+",
        verbose_name="Usuario",
    )
    accion = models.CharField(max_length=20, choices=Accion.OPCIONES, verbose_name="Acción")
    entidad = models.CharField(max_length=60, verbose_name="Entidad")
    entidad_id = models.BigIntegerField(verbose_name="Identificador del registro")
    codigo_entidad = models.CharField(max_length=20, null=True, blank=True, verbose_name="Código")
    valores_anteriores = models.JSONField(null=True, blank=True, verbose_name="Valores anteriores")
    valores_nuevos = models.JSONField(null=True, blank=True, verbose_name="Valores nuevos")
    motivo = models.TextField(null=True, blank=True, verbose_name="Motivo")
    direccion_ip = models.GenericIPAddressField(null=True, blank=True, verbose_name="Dirección IP")

    class Meta:
        db_table = "evento_auditoria"
        verbose_name = "Evento de auditoría"
        verbose_name_plural = "Eventos de auditoría"
        ordering = ["-fecha_hora", "-id"]
        constraints = [
            models.CheckConstraint(
                condition=models.Q(
                    accion__in=[
                        "CREAR",
                        "MODIFICAR",
                        "CAMBIAR_ESTADO",
                        "ANULAR",
                        "DESACTIVAR",
                        "INICIAR_SESION",
                        "SESION_FALLIDA",
                    ]
                ),
                name="ck_evento_auditoria_accion",
            ),
        ]
        indexes = [
            models.Index(fields=["usuario"], name="ix_evento_auditoria_usuario"),
            models.Index(fields=["entidad", "entidad_id"], name="ix_auditoria_entidad"),
            models.Index(fields=["usuario", "-fecha_hora"], name="ix_auditoria_usuario_fecha"),
            models.Index(fields=["-fecha_hora"], name="ix_auditoria_fecha"),
            models.Index(
                fields=["codigo_entidad"],
                condition=models.Q(codigo_entidad__isnull=False),
                name="ix_auditoria_codigo",
            ),
        ]

    def __str__(self):
        return f"{self.fecha_hora:%Y-%m-%d %H:%M} {self.accion} {self.entidad} {self.entidad_id}"
