"""Tabla pedidos.rol (D07, ADR-18): los tres perfiles del sistema (RF02)."""

from django.db import models

from core.utilidades.base_de_datos import clave_primaria


class Rol(models.Model):
    """Perfil de un usuario. Solo existen los tres del RF02; se cargan en la migración de datos."""

    id = clave_primaria()

    class Nombre(models.TextChoices):
        UNIDAD_MINERA = "UNIDAD_MINERA", "Personal de Unidad Minera"
        OFICINA = "OFICINA", "Personal de Oficina"
        ADMINISTRADOR = "ADMINISTRADOR", "Administrador"

    nombre = models.CharField(
        max_length=20,
        choices=Nombre.choices,
        db_comment="Código del perfil: UNIDAD_MINERA, OFICINA o ADMINISTRADOR.",
    )

    class Meta:
        db_table = "rol"
        db_table_comment = (
            "Perfiles del sistema (RF02): Personal de Unidad Minera, Personal de Oficina "
            "y Administrador."
        )
        ordering = ["id"]
        constraints = [
            models.UniqueConstraint(fields=["nombre"], name="uq_rol_nombre"),
            models.CheckConstraint(
                condition=models.Q(nombre__in=["UNIDAD_MINERA", "OFICINA", "ADMINISTRADOR"]),
                name="ck_rol_nombre",
            ),
        ]

    def __str__(self) -> str:
        return self.get_nombre_display()
