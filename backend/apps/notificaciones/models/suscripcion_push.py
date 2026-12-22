from django.conf import settings
from django.db import models
from django.db.models.functions import Now


class SuscripcionPush(models.Model):
    """El permiso que un navegador dio para recibir Web Push (RF41, ADR-06). Una persona puede
    tener varios teléfonos; `endpoint` identifica a cada navegador.

    Cuando el servicio push responde que ya no existe, se desactiva: no se borra (RN19).
    """

    usuario = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        db_index=False,
        related_name="+",
        verbose_name="Usuario",
    )
    endpoint = models.TextField(verbose_name="Dirección del servicio push")
    clave_p256dh = models.CharField(max_length=200, verbose_name="Clave pública del navegador")
    clave_auth = models.CharField(max_length=100, verbose_name="Clave de autenticación")
    agente_usuario = models.CharField(
        max_length=300, null=True, blank=True, verbose_name="Navegador"
    )
    activo = models.BooleanField(default=True, db_default=True, verbose_name="Activa")
    fecha_creacion = models.DateTimeField(db_default=Now(), verbose_name="Fecha de registro")
    fecha_ultimo_envio = models.DateTimeField(null=True, blank=True, verbose_name="Último envío")

    class Meta:
        db_table = "suscripcion_push"
        verbose_name = "Suscripción push"
        verbose_name_plural = "Suscripciones push"
        ordering = ["id"]
        constraints = [
            models.UniqueConstraint(fields=["endpoint"], name="uq_suscripcion_push_endpoint")
        ]
        indexes = [models.Index(fields=["usuario"], name="ix_suscripcion_push_usuario")]

    def __str__(self):
        return f"{self.usuario_id}: {self.endpoint[:40]}"
