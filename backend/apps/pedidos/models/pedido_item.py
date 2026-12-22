from django.conf import settings
from django.db import models
from django.db.models.functions import Now

from .pedido import Pedido


class PedidoItem(models.Model):
    """Línea de un pedido: qué, cuánto y en qué estado va (RF06, D03 §8.1).

    El estado solo lo cambian los servicios con la tabla de transiciones de `services/estados.py`.
    Las líneas que nacen de una división o una reposición apuntan a su línea de origen. El índice
    de búsqueda por descripción (ix_pedido_item_descripcion_trgm) lo crea la migración con SQL.
    """

    DIVISION_PARCIAL = "DIVISION_PARCIAL"
    DIVISION_DESPACHO = "DIVISION_DESPACHO"
    DIVISION_RECEPCION = "DIVISION_RECEPCION"
    REPOSICION = "REPOSICION"
    TIPOS_DE_ORIGEN = [
        (DIVISION_PARCIAL, "División parcial"),
        (DIVISION_DESPACHO, "División al despachar"),
        (DIVISION_RECEPCION, "División al recibir"),
        (REPOSICION, "Reposición"),
    ]

    REGISTRADO = "REGISTRADO"
    EN_CONSULTA = "EN_CONSULTA"
    POR_COMPRAR = "POR_COMPRAR"
    EN_ALMACEN = "EN_ALMACEN"
    POSTERGADO = "POSTERGADO"
    DESPACHADO = "DESPACHADO"
    RECIBIDO = "RECIBIDO"
    RECIBIDO_CON_OBSERVACION = "RECIBIDO_CON_OBSERVACION"
    FALTANTE = "FALTANTE"
    NO_ENVIADO = "NO_ENVIADO"
    ANULADO = "ANULADO"
    ESTADOS = [
        (REGISTRADO, "Registrado"),
        (EN_CONSULTA, "En consulta"),
        (POR_COMPRAR, "Por comprar"),
        (EN_ALMACEN, "En almacén"),
        (POSTERGADO, "Postergado"),
        (DESPACHADO, "Despachado"),
        (RECIBIDO, "Recibido"),
        (RECIBIDO_CON_OBSERVACION, "Recibido con observación"),
        (FALTANTE, "Faltante"),
        (NO_ENVIADO, "No enviado"),
        (ANULADO, "Anulado"),
    ]

    pedido = models.ForeignKey(
        Pedido,
        on_delete=models.PROTECT,
        db_index=False,
        related_name="items",
        verbose_name="Pedido",
    )
    item_origen = models.ForeignKey(
        "self",
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        db_index=False,
        related_name="derivados",
        verbose_name="Línea de origen",
    )
    tipo_origen = models.CharField(
        max_length=20, choices=TIPOS_DE_ORIGEN, null=True, blank=True, verbose_name="Tipo de origen"
    )
    descripcion = models.CharField(max_length=200, verbose_name="Descripción")
    cantidad = models.DecimalField(max_digits=12, decimal_places=3, verbose_name="Cantidad")
    unidad_medida = models.ForeignKey(
        "catalogos.UnidadMedida",
        on_delete=models.PROTECT,
        db_index=False,
        related_name="+",
        verbose_name="Unidad de medida",
    )
    categoria_item = models.ForeignKey(
        "catalogos.CategoriaItem",
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        db_index=False,
        related_name="+",
        verbose_name="Categoría",
    )
    item_catalogo = models.ForeignKey(
        "catalogos.ItemCatalogo",
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        db_index=False,
        related_name="+",
        verbose_name="Ítem del catálogo",
    )
    finalidad_uso = models.CharField(max_length=200, null=True, blank=True, verbose_name="Para qué")
    foto = models.FileField(
        upload_to="fotos/items/%Y/%m", max_length=255, null=True, blank=True, verbose_name="Foto"
    )
    marca_preferida = models.CharField(
        max_length=80, null=True, blank=True, verbose_name="Marca preferida"
    )
    medida_especificacion = models.CharField(
        max_length=80, null=True, blank=True, verbose_name="Medida o especificación"
    )
    equipo_destino = models.CharField(
        max_length=120, null=True, blank=True, verbose_name="Equipo de destino"
    )
    reemplaza_malogrado = models.BooleanField(
        default=False, db_default=False, verbose_name="Reemplaza a uno malogrado"
    )
    perecible = models.BooleanField(default=False, db_default=False, verbose_name="Perecible")
    observacion = models.TextField(null=True, blank=True, verbose_name="Observación")
    estado = models.CharField(
        max_length=30,
        choices=ESTADOS,
        default=REGISTRADO,
        db_default=REGISTRADO,
        verbose_name="Estado",
    )
    descripcion_reemplazo = models.CharField(
        max_length=200, null=True, blank=True, verbose_name="Sustituto"
    )
    motivo_no_envio = models.ForeignKey(
        "catalogos.MotivoNoEnvio",
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        db_index=False,
        related_name="+",
        verbose_name="Motivo de no envío",
    )
    comentario_no_envio = models.TextField(
        null=True, blank=True, verbose_name="Comentario del no envío"
    )
    motivo_postergacion = models.CharField(
        max_length=200, null=True, blank=True, verbose_name="Motivo de la postergación"
    )
    fecha_prevista = models.DateField(null=True, blank=True, verbose_name="Fecha prevista")
    fecha_hora_compra = models.DateTimeField(
        null=True, blank=True, verbose_name="Fecha de la compra"
    )
    proveedor = models.CharField(max_length=120, null=True, blank=True, verbose_name="Proveedor")
    motivo_anulacion = models.TextField(null=True, blank=True, verbose_name="Motivo de anulación")
    fecha_anulacion = models.DateTimeField(null=True, blank=True, verbose_name="Fecha de anulación")
    usuario_anulacion = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        db_index=False,
        related_name="+",
        verbose_name="Anulado por",
    )
    fecha_registro = models.DateTimeField(db_default=Now(), verbose_name="Fecha de registro")
    usuario_registro = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        db_index=False,
        related_name="+",
        verbose_name="Registrado por",
    )
    version = models.IntegerField(default=1, db_default=1, verbose_name="Versión")

    class Meta:
        db_table = "pedido_item"
        verbose_name = "Ítem del pedido"
        verbose_name_plural = "Ítems del pedido"
        ordering = ["id"]
        constraints = [
            models.CheckConstraint(
                condition=models.Q(
                    tipo_origen__in=[
                        "DIVISION_PARCIAL",
                        "DIVISION_DESPACHO",
                        "DIVISION_RECEPCION",
                        "REPOSICION",
                    ]
                ),
                name="ck_pedido_item_tipo_origen",
            ),
            models.CheckConstraint(
                condition=models.Q(cantidad__gt=0), name="ck_pedido_item_cantidad"
            ),
            models.CheckConstraint(
                condition=models.Q(
                    estado__in=[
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
                name="ck_pedido_item_estado",
            ),
            models.CheckConstraint(
                condition=models.Q(version__gt=0), name="ck_pedido_item_version"
            ),
            models.CheckConstraint(
                condition=models.Q(item_origen__isnull=True, tipo_origen__isnull=True)
                | models.Q(item_origen__isnull=False, tipo_origen__isnull=False),
                name="ck_pedido_item_01",
            ),
            models.CheckConstraint(
                condition=~models.Q(estado="NO_ENVIADO") | models.Q(motivo_no_envio__isnull=False),
                name="ck_pedido_item_02",
            ),
            models.CheckConstraint(
                condition=~models.Q(estado="POSTERGADO")
                | models.Q(motivo_postergacion__isnull=False, fecha_prevista__isnull=False),
                name="ck_pedido_item_03",
            ),
            models.CheckConstraint(
                condition=~models.Q(estado="ANULADO")
                | models.Q(
                    motivo_anulacion__isnull=False,
                    fecha_anulacion__isnull=False,
                    usuario_anulacion__isnull=False,
                ),
                name="ck_pedido_item_04",
            ),
            models.CheckConstraint(
                condition=models.Q(descripcion_reemplazo__isnull=True)
                | ~models.Q(estado__in=["REGISTRADO", "EN_CONSULTA"]),
                name="ck_pedido_item_05",
            ),
            models.CheckConstraint(
                condition=models.Q(item_origen__isnull=True)
                | ~models.Q(item_origen=models.F("id")),
                name="ck_pedido_item_06",
            ),
        ]
        indexes = [
            models.Index(fields=["pedido"], name="ix_pedido_item_pedido"),
            models.Index(fields=["item_origen"], name="ix_pedido_item_item_origen"),
            models.Index(fields=["unidad_medida"], name="ix_pedido_item_unidad_medida"),
            models.Index(fields=["categoria_item"], name="ix_pedido_item_categoria_item"),
            models.Index(fields=["item_catalogo"], name="ix_pedido_item_item_catalogo"),
            models.Index(fields=["motivo_no_envio"], name="ix_pedido_item_motivo_no_envio"),
            models.Index(fields=["usuario_anulacion"], name="ix_pedido_item_usuario_anulacion"),
            models.Index(fields=["usuario_registro"], name="ix_pedido_item_usuario_registro"),
            models.Index(fields=["estado"], name="ix_pedido_item_estado"),
            models.Index(
                fields=["fecha_prevista"],
                condition=models.Q(estado="POSTERGADO"),
                name="ix_pedido_item_postergado",
            ),
        ]

    def __str__(self):
        return f"{self.cantidad} {self.descripcion}"
