from django.db import models


class ContadorCorrelativo(models.Model):
    """Último número usado de cada código por año: PED, DES y MAN (RN18, HT02 CA2 y CA3).

    No se escribe desde Django: lo maneja la función `pedidos.siguiente_correlativo`
    (common/correlativo.py). Vive en `common` porque lo usan pedidos, despachos y mantenimiento.
    """

    PREFIJOS = [("PED", "Pedido"), ("DES", "Despacho"), ("MAN", "Mantenimiento")]

    prefijo = models.CharField(max_length=3, choices=PREFIJOS, verbose_name="Prefijo")
    anio = models.SmallIntegerField(verbose_name="Año")
    ultimo_valor = models.IntegerField(default=0, db_default=0, verbose_name="Último valor")

    class Meta:
        db_table = "contador_correlativo"
        verbose_name = "Contador de correlativos"
        verbose_name_plural = "Contadores de correlativos"
        constraints = [
            models.CheckConstraint(
                condition=models.Q(prefijo__in=["PED", "DES", "MAN"]),
                name="ck_contador_correlativo_prefijo",
            ),
            models.CheckConstraint(
                condition=models.Q(anio__gte=2026, anio__lte=2100),
                name="ck_contador_correlativo_anio",
            ),
            models.CheckConstraint(
                condition=models.Q(ultimo_valor__gte=0, ultimo_valor__lte=99999),
                name="ck_contador_correlativo_ultimo_valor",
            ),
            models.UniqueConstraint(
                fields=["prefijo", "anio"], name="uq_contador_correlativo_prefijo_anio"
            ),
        ]

    def __str__(self):
        return f"{self.prefijo}-{self.anio}: {self.ultimo_valor}"
