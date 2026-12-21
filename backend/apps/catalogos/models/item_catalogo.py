from django.conf import settings
from django.db import models
from django.db.models.functions import Now

from .categoria_item import CategoriaItem
from .normalizar import Normalizar
from .unidad_medida import UnidadMedida


class ItemCatalogo(models.Model):
    """Descripción que se sugiere al escribir un pedido (RF07) y que crece con el uso (RF49).

    La unidad y la categoría son las que se sugieren: las del último pedido que la usó. Un ítem
    incorporado por error se desactiva y deja de sugerirse; los pedidos que lo usaron no cambian
    (CU-01.5 CA5.3).

    El índice de búsqueda por parte del texto (ix_item_catalogo_nombre_trgm) lo crea la migración
    0001 con SQL: Django no sabe escribir una función con clase de operador.
    """

    nombre = models.CharField(max_length=200, verbose_name="Descripción")
    unidad_medida = models.ForeignKey(
        UnidadMedida,
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        db_index=False,  # el índice lleva el nombre del D07, en Meta
        related_name="items",
        verbose_name="Unidad sugerida",
    )
    categoria_item = models.ForeignKey(
        CategoriaItem,
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        db_index=False,
        related_name="items",
        verbose_name="Categoría sugerida",
    )
    usuario_creacion = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        db_index=False,
        related_name="+",
        verbose_name="Incorporado por",
    )
    activo = models.BooleanField(default=True, db_default=True, verbose_name="Activo")
    fecha_creacion = models.DateTimeField(db_default=Now(), verbose_name="Fecha de creación")

    class Meta:
        db_table = "item_catalogo"
        verbose_name = "Ítem del catálogo"
        verbose_name_plural = "Ítems del catálogo"
        ordering = ["nombre"]
        constraints = [
            models.UniqueConstraint(Normalizar("nombre"), name="ux_item_catalogo_nombre"),
        ]
        indexes = [
            models.Index(fields=["unidad_medida"], name="ix_item_catalogo_unidad_medida"),
            models.Index(fields=["categoria_item"], name="ix_item_catalogo_categoria_item"),
            models.Index(fields=["usuario_creacion"], name="ix_item_catalogo_usuario_creacion"),
        ]

    def __str__(self):
        return self.nombre
