from django.conf import settings
from django.db import models
from django.db.models.functions import Now
from django.db.models.lookups import LessThanOrEqual


class Notificacion(models.Model):
    """Un aviso en la bandeja de una persona (RF42). Se guarda siempre, haya o no Web Push: quien
    rechazó los avisos del teléfono lo encuentra aquí (CU-08.2 CA2.4).

    `despacho_id` y `orden_mantenimiento_id` reciben su llave foránea con esas tablas (módulos 7
    y 8), como `historial_estado_item.despacho_id`.
    """

    PEDIDO_NUEVO = "PEDIDO_NUEVO"
    PEDIDO_URGENTE = "PEDIDO_URGENTE"
    ASIGNACION = "ASIGNACION"
    CONSULTA = "CONSULTA"
    RESPUESTA_CONSULTA = "RESPUESTA_CONSULTA"
    NO_ENVIO = "NO_ENVIO"
    POSTERGACION = "POSTERGACION"
    ANULACION_ITEM = "ANULACION_ITEM"
    DESPACHO = "DESPACHO"
    FALTANTE = "FALTANTE"
    ORDEN_MANTENIMIENTO = "ORDEN_MANTENIMIENTO"
    ALERTA_PLAZO = "ALERTA_PLAZO"
    TIPOS = [
        (PEDIDO_NUEVO, "Pedido nuevo"),
        (PEDIDO_URGENTE, "Pedido urgente"),
        (ASIGNACION, "Asignación"),
        (CONSULTA, "Consulta"),
        (RESPUESTA_CONSULTA, "Respuesta a una consulta"),
        (NO_ENVIO, "No se enviará"),
        (POSTERGACION, "Postergación"),
        (ANULACION_ITEM, "Anulación"),
        (DESPACHO, "Despacho"),
        (FALTANTE, "Faltante"),
        (ORDEN_MANTENIMIENTO, "Orden de mantenimiento"),
        (ALERTA_PLAZO, "Alerta por plazo"),
    ]

    PENDIENTE = "PENDIENTE"
    ENVIADA = "ENVIADA"
    FALLIDA = "FALLIDA"
    SIN_SUSCRIPCION = "SIN_SUSCRIPCION"
    ESTADOS_DE_ENVIO = [
        (PENDIENTE, "Pendiente"),
        (ENVIADA, "Enviada"),
        (FALLIDA, "Fallida"),
        (SIN_SUSCRIPCION, "Sin suscripción"),
    ]

    usuario_destino = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        db_index=False,  # los índices llevan los nombres del D07, en Meta
        related_name="+",
        verbose_name="Destinatario",
    )
    tipo = models.CharField(max_length=25, choices=TIPOS, verbose_name="Tipo")
    titulo = models.CharField(max_length=120, verbose_name="Título")
    mensaje = models.CharField(max_length=300, verbose_name="Mensaje")
    enlace = models.CharField(max_length=200, null=True, blank=True, verbose_name="Enlace")
    pedido = models.ForeignKey(
        "pedidos.Pedido",
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        db_index=False,
        related_name="+",
        verbose_name="Pedido",
    )
    despacho_id = models.BigIntegerField(null=True, blank=True, verbose_name="Despacho")
    orden_mantenimiento_id = models.BigIntegerField(
        null=True, blank=True, verbose_name="Orden de mantenimiento"
    )
    fecha_creacion = models.DateTimeField(db_default=Now(), verbose_name="Fecha")
    fecha_lectura = models.DateTimeField(null=True, blank=True, verbose_name="Fecha de lectura")
    estado_envio = models.CharField(
        max_length=15,
        choices=ESTADOS_DE_ENVIO,
        default=PENDIENTE,
        db_default=PENDIENTE,
        verbose_name="Estado del envío",
    )
    intentos = models.SmallIntegerField(default=0, db_default=0, verbose_name="Intentos de envío")
    fecha_envio = models.DateTimeField(null=True, blank=True, verbose_name="Fecha de envío")

    class Meta:
        db_table = "notificacion"
        verbose_name = "Notificación"
        verbose_name_plural = "Notificaciones"
        ordering = ["-fecha_creacion", "-id"]
        constraints = [
            models.CheckConstraint(
                condition=models.Q(
                    tipo__in=[
                        "PEDIDO_NUEVO",
                        "PEDIDO_URGENTE",
                        "ASIGNACION",
                        "CONSULTA",
                        "RESPUESTA_CONSULTA",
                        "NO_ENVIO",
                        "POSTERGACION",
                        "ANULACION_ITEM",
                        "DESPACHO",
                        "FALTANTE",
                        "ORDEN_MANTENIMIENTO",
                        "ALERTA_PLAZO",
                    ]
                ),
                name="ck_notificacion_tipo",
            ),
            models.CheckConstraint(
                condition=models.Q(
                    estado_envio__in=["PENDIENTE", "ENVIADA", "FALLIDA", "SIN_SUSCRIPCION"]
                ),
                name="ck_notificacion_estado_envio",
            ),
            models.CheckConstraint(
                condition=models.Q(intentos__gte=0), name="ck_notificacion_intentos"
            ),
            models.CheckConstraint(
                # num_nonnulls(pedido_id, despacho_id, orden_mantenimiento_id) <= 1, como el D07
                condition=LessThanOrEqual(
                    models.Func(
                        models.F("pedido_id"),
                        models.F("despacho_id"),
                        models.F("orden_mantenimiento_id"),
                        function="num_nonnulls",
                        output_field=models.IntegerField(),
                    ),
                    1,
                ),
                name="ck_notificacion_01",
            ),
        ]
        indexes = [
            models.Index(fields=["usuario_destino"], name="ix_notificacion_usuario_destino"),
            models.Index(fields=["pedido"], name="ix_notificacion_pedido"),
            models.Index(fields=["despacho_id"], name="ix_notificacion_despacho"),
            models.Index(
                fields=["orden_mantenimiento_id"], name="ix_notificacion_orden_mantenimiento"
            ),
            models.Index(
                fields=["usuario_destino", "-fecha_creacion"],
                condition=models.Q(fecha_lectura__isnull=True),
                name="ix_notificacion_no_leida",
            ),
            models.Index(
                fields=["fecha_creacion"],
                condition=models.Q(estado_envio="PENDIENTE"),
                name="ix_notificacion_push_pendiente",
            ),
        ]

    def __str__(self):
        return self.titulo
