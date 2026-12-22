from django.conf import settings
from django.db import models
from django.db.models.functions import Cast, Now

# El día en Lima en que se llenó el pedido, como lo escribe el D07 en ck_pedido_02.
DIA_DEL_DISPOSITIVO_EN_LIMA = Cast(
    models.Func(
        models.F("fecha_hora_dispositivo"),
        template="%(expressions)s AT TIME ZONE 'America/Lima'",
        output_field=models.DateTimeField(),
    ),
    output_field=models.DateField(),
)


class Pedido(models.Model):
    """Requerimiento de la unidad minera: la cabecera de uno o varios ítems (RF05, CU-02.1).

    `estado` no se registra a mano: lo calcula `services/estado_pedido.py` a partir de sus ítems
    y sus lecturas (RN02). `uuid_cliente` lo crea el teléfono y hace que un envío repetido no
    duplique el pedido (CU-02.3 CA3.3). Nunca se borra: se anula (RN19).
    """

    REGULAR = "REGULAR"
    SEMANAL_VIVERES = "SEMANAL_VIVERES"
    URGENTE = "URGENTE"
    TIPOS = [(REGULAR, "Regular"), (SEMANAL_VIVERES, "Semanal de víveres"), (URGENTE, "Urgente")]

    ENVIADO = "ENVIADO"
    LEIDO = "LEIDO"
    EN_ATENCION = "EN_ATENCION"
    DESPACHO_PARCIAL = "DESPACHO_PARCIAL"
    DESPACHADO = "DESPACHADO"
    RECIBIDO_CON_PENDIENTES = "RECIBIDO_CON_PENDIENTES"
    CERRADO = "CERRADO"
    ANULADO = "ANULADO"
    ESTADOS = [
        (ENVIADO, "Enviado"),
        (LEIDO, "Leído"),
        (EN_ATENCION, "En atención"),
        (DESPACHO_PARCIAL, "Despacho parcial"),
        (DESPACHADO, "Despachado"),
        (RECIBIDO_CON_PENDIENTES, "Recibido con pendientes"),
        (CERRADO, "Cerrado"),
        (ANULADO, "Anulado"),
    ]

    SISTEMA = "SISTEMA"
    LLAMADA = "LLAMADA"
    MENSAJERIA = "MENSAJERIA"
    CANALES = [(SISTEMA, "Sistema"), (LLAMADA, "Llamada"), (MENSAJERIA, "Mensajería")]

    codigo = models.CharField(max_length=15, verbose_name="Código")
    uuid_cliente = models.UUIDField(verbose_name="Identificador del dispositivo")
    tipo = models.CharField(max_length=20, choices=TIPOS, verbose_name="Tipo")
    estado = models.CharField(
        max_length=25,
        choices=ESTADOS,
        default=ENVIADO,
        db_default=ENVIADO,
        verbose_name="Estado",
    )
    fecha_necesaria = models.DateField(verbose_name="Fecha en que se necesita")
    frente_area = models.ForeignKey(
        "catalogos.FrenteArea",
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        db_index=False,  # los índices llevan los nombres del D07, en Meta
        related_name="pedidos",
        verbose_name="Frente o área",
    )
    motivo_urgencia = models.CharField(
        max_length=200, null=True, blank=True, verbose_name="Motivo de la urgencia"
    )
    observacion = models.TextField(null=True, blank=True, verbose_name="Observación")
    canal = models.CharField(
        max_length=12,
        choices=CANALES,
        default=SISTEMA,
        db_default=SISTEMA,
        verbose_name="Canal de origen",
    )
    fecha_hora_dispositivo = models.DateTimeField(verbose_name="Fecha y hora del dispositivo")
    fecha_registro = models.DateTimeField(db_default=Now(), verbose_name="Fecha de registro")
    fecha_cierre = models.DateTimeField(null=True, blank=True, verbose_name="Fecha de cierre")
    motivo_anulacion = models.TextField(null=True, blank=True, verbose_name="Motivo de anulación")
    fecha_anulacion = models.DateTimeField(null=True, blank=True, verbose_name="Fecha de anulación")
    usuario_solicitante = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        db_index=False,
        related_name="+",
        verbose_name="Solicitante",
    )
    usuario_registro = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        db_index=False,
        related_name="+",
        verbose_name="Registrado por",
    )
    usuario_anulacion = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        db_index=False,
        related_name="+",
        verbose_name="Anulado por",
    )
    version = models.IntegerField(default=1, db_default=1, verbose_name="Versión")

    class Meta:
        db_table = "pedido"
        verbose_name = "Pedido"
        verbose_name_plural = "Pedidos"
        ordering = ["-fecha_registro", "-id"]
        constraints = [
            models.UniqueConstraint(fields=["codigo"], name="uq_pedido_codigo"),
            models.UniqueConstraint(fields=["uuid_cliente"], name="uq_pedido_uuid_cliente"),
            models.CheckConstraint(
                condition=models.Q(codigo__regex=r"^PED-[0-9]{4}-[0-9]{5}$"),
                name="ck_pedido_codigo",
            ),
            models.CheckConstraint(
                condition=models.Q(tipo__in=["REGULAR", "SEMANAL_VIVERES", "URGENTE"]),
                name="ck_pedido_tipo",
            ),
            models.CheckConstraint(
                condition=models.Q(
                    estado__in=[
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
                name="ck_pedido_estado",
            ),
            models.CheckConstraint(
                condition=models.Q(canal__in=["SISTEMA", "LLAMADA", "MENSAJERIA"]),
                name="ck_pedido_canal",
            ),
            models.CheckConstraint(condition=models.Q(version__gt=0), name="ck_pedido_version"),
            models.CheckConstraint(
                condition=~models.Q(tipo="URGENTE") | models.Q(motivo_urgencia__isnull=False),
                name="ck_pedido_01",
            ),
            models.CheckConstraint(
                condition=models.Q(fecha_necesaria__gte=DIA_DEL_DISPOSITIVO_EN_LIMA),
                name="ck_pedido_02",
            ),
            models.CheckConstraint(
                condition=models.Q(fecha_anulacion__isnull=True)
                | models.Q(motivo_anulacion__isnull=False, usuario_anulacion__isnull=False),
                name="ck_pedido_03",
            ),
            models.CheckConstraint(
                condition=models.Q(canal="SISTEMA")
                | ~models.Q(usuario_registro=models.F("usuario_solicitante")),
                name="ck_pedido_04",
            ),
        ]
        indexes = [
            models.Index(fields=["frente_area"], name="ix_pedido_frente_area"),
            models.Index(fields=["usuario_solicitante"], name="ix_pedido_usuario_solicitante"),
            models.Index(fields=["usuario_registro"], name="ix_pedido_usuario_registro"),
            models.Index(fields=["usuario_anulacion"], name="ix_pedido_usuario_anulacion"),
            models.Index(fields=["estado", "-fecha_registro"], name="ix_pedido_estado_fecha"),
            models.Index(fields=["fecha_necesaria"], name="ix_pedido_fecha_necesaria"),
        ]

    def __str__(self):
        return self.codigo
