"""Tabla pedidos.usuario (D07, ADR-18): usuarios propios del sistema.

Mismos campos y tipos que la tabla de usuarios del sistema de ingresos de mineral (modelo de usuario
de Django), para que una integración futura no obligue a transformar datos (RNF17). Sin correo: la
contraseña la restablece el Administrador (RF04).
"""

from django.contrib.auth.models import AbstractBaseUser, BaseUserManager, PermissionsMixin
from django.db import models

from core.utilidades.base_de_datos import ahora_en_la_base, clave_primaria

from .rol import Rol


class UsuarioManager(BaseUserManager):
    """Crea usuarios con la contraseña cifrada y el nombre de usuario en minúsculas."""

    def create_user(self, username, password, nombres, apellidos, rol, **otros_campos):
        """Usuario activo con su perfil.

        Ejemplo: create_user('JPerez', 'clave', 'Juan', 'Pérez', rol_oficina).
        """
        usuario = self.model(
            username=username.strip().lower(),  # 'JPerez' → 'jperez' (CU-01.2 CA2.2)
            nombres=nombres,
            apellidos=apellidos,
            rol=rol,
            **otros_campos,
        )
        usuario.set_password(password)
        usuario.save(using=self._db)
        return usuario

    def create_superuser(self, username, password, nombres, apellidos, **otros_campos):
        """Primer Administrador del sistema, desde `python manage.py createsuperuser`."""
        rol_administrador = Rol.objects.get(nombre=Rol.Nombre.ADMINISTRADOR)
        otros_campos.setdefault("is_staff", True)
        otros_campos.setdefault("is_superuser", True)
        return self.create_user(
            username, password, nombres, apellidos, rol_administrador, **otros_campos
        )


class Usuario(AbstractBaseUser, PermissionsMixin):
    """Persona que usa el sistema, con uno de los tres perfiles del RF02."""

    id = clave_primaria()

    # 1. Campos del modelo de usuario de Django (se redefinen para llevar el comentario del D07)
    password = models.CharField(
        max_length=128,
        db_comment="Contraseña cifrada con el algoritmo de Django (RNF10). Nunca se muestra.",
    )
    last_login = models.DateTimeField(
        null=True, blank=True, db_comment="Último ingreso correcto (W29 «último acceso»)."
    )
    is_superuser = models.BooleanField(
        default=False,
        db_default=False,
        db_comment="Campo del modelo de usuario de Django; no da permisos en este sistema.",
    )

    # 2. Datos de la persona y su perfil
    username = models.CharField(
        max_length=50,
        db_comment="Nombre de usuario para iniciar sesión, en minúsculas; único (CU-01.2 CA2.2).",
    )
    nombres = models.CharField(max_length=100, db_comment="Nombres de la persona.")
    apellidos = models.CharField(max_length=100, db_comment="Apellidos de la persona.")
    rol = models.ForeignKey(
        Rol,
        on_delete=models.PROTECT,
        db_index=False,  # el índice lleva el nombre del D07 (ix_usuario_rol), declarado en Meta
        db_comment="Perfil del usuario en este sistema (RF02).",
    )
    cargo = models.CharField(
        max_length=80,
        null=True,
        blank=True,
        db_comment=(
            "Cargo o función (por ejemplo, encargado de cocina para los pedidos semanales "
            "de víveres, RN21)."
        ),
    )

    # 3. Estado de la cuenta
    is_active = models.BooleanField(
        default=True,
        db_default=True,
        db_comment=(
            "Baja lógica: FALSE impide el ingreso y conserva su historial (CU-01.2 CA2.3, RN19)."
        ),
    )
    is_staff = models.BooleanField(
        default=False,
        db_default=False,
        db_comment=(
            "Campo del modelo de usuario de Django; acceso al panel de administración de Django."
        ),
    )
    date_joined = models.DateTimeField(
        db_default=ahora_en_la_base(), db_comment="Fecha y hora de registro (servidor)."
    )

    # 4. Bloqueo por intentos (RNF22, ADR-09) y cambio obligatorio de clave (CU-01.3 CA3.4)
    intentos_fallidos = models.SmallIntegerField(
        default=0,
        db_default=0,
        db_comment="Intentos fallidos consecutivos; se reinicia con un ingreso correcto (RNF22).",
    )
    bloqueado_hasta = models.DateTimeField(
        null=True,
        blank=True,
        db_comment=(
            "Fin del bloqueo temporal tras el quinto intento fallido (RNF22, CU-01.1 CA1.3)."
        ),
    )
    debe_cambiar_clave = models.BooleanField(
        default=False,
        db_default=False,
        db_comment=(
            "TRUE tras un restablecimiento por el Administrador: debe cambiarla al ingresar "
            "(CU-01.3 CA3.4)."
        ),
    )

    USERNAME_FIELD = "username"
    REQUIRED_FIELDS = ["nombres", "apellidos"]

    objects = UsuarioManager()

    class Meta:
        db_table = "usuario"
        db_table_comment = (
            "Usuarios del sistema (RF01 a RF04). Sin correo: la contraseña la restablece "
            "el Administrador (ADR-18)."
        )
        ordering = ["username"]
        constraints = [
            models.UniqueConstraint(fields=["username"], name="uq_usuario_username"),
            models.CheckConstraint(
                condition=models.Q(intentos_fallidos__gte=0), name="ck_usuario_intentos_fallidos"
            ),
        ]
        indexes = [models.Index(fields=["rol"], name="ix_usuario_rol")]

    def __str__(self) -> str:
        return f"{self.nombres} {self.apellidos} ({self.username})"

    def tiene_perfil(self, nombre_del_perfil: str) -> bool:
        """True si el usuario tiene ese perfil. Ejemplo: tiene_perfil('OFICINA')."""
        return self.rol.nombre == nombre_del_perfil
