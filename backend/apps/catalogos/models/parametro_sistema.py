from django.conf import settings
from django.db import models
from django.db.models.functions import Now


class ParametroSistema(models.Model):
    """Valor de operación que el Administrador cambia sin tocar el código (RF50, CU-01.6): plazos
    de alerta, intentos de acceso, duración de la sesión…

    Todos los valores se guardan como texto; `tipo_dato` dice cómo leerlos. No se crean ni se
    borran desde la API: vienen en la migración de datos.
    """

    ENTERO = "ENTERO"
    DECIMAL = "DECIMAL"
    TEXTO = "TEXTO"
    BOOLEANO = "BOOLEANO"
    TIPOS_DE_DATO = [
        (ENTERO, "Entero"),
        (DECIMAL, "Decimal"),
        (TEXTO, "Texto"),
        (BOOLEANO, "Booleano"),
    ]

    clave = models.CharField(max_length=60, verbose_name="Clave")
    valor = models.CharField(max_length=200, verbose_name="Valor")
    tipo_dato = models.CharField(max_length=10, choices=TIPOS_DE_DATO, verbose_name="Tipo de dato")
    descripcion = models.CharField(max_length=250, verbose_name="Descripción")
    fecha_actualizacion = models.DateTimeField(db_default=Now(), verbose_name="Última modificación")
    usuario_actualizacion = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        db_index=False,  # el índice lleva el nombre del D07, en Meta
        related_name="+",
        verbose_name="Modificado por",
    )

    class Meta:
        db_table = "parametro_sistema"
        verbose_name = "Parámetro del sistema"
        verbose_name_plural = "Parámetros del sistema"
        ordering = ["clave"]
        constraints = [
            models.UniqueConstraint(fields=["clave"], name="uq_parametro_sistema_clave"),
            models.CheckConstraint(
                condition=models.Q(tipo_dato__in=["ENTERO", "DECIMAL", "TEXTO", "BOOLEANO"]),
                name="ck_parametro_sistema_tipo_dato",
            ),
        ]
        indexes = [
            models.Index(
                fields=["usuario_actualizacion"], name="ix_parametro_sistema_usuario_actualizacion"
            ),
        ]

    def __str__(self):
        return f"{self.clave} = {self.valor}"
