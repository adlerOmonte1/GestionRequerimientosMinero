from django.contrib.auth.base_user import AbstractBaseUser, BaseUserManager
from django.contrib.auth.models import PermissionsMixin
from django.db import models
from django.db.models.functions import Now

from .rol import Rol


class UsuarioManager(BaseUserManager):
    """`create_user` y `create_superuser` son obligatorios en un modelo de usuario propio.

    La creación de usuarios desde la API (CU-01.2) no pasa por aquí: la hace
    `apps.cuentas.services.usuarios.crear_usuario`, que además aplica las reglas de negocio. Este
    manager solo cubre lo que Django necesita: `createsuperuser`, el comando `crear_administrador`
    y las pruebas.
    """

    use_in_migrations = True

    def create_user(self, username, password, nombres, apellidos, rol, **extra_campos):
        usuario = self.model(
            username=username.strip().lower(),  # 'JPerez' → 'jperez' (CU-01.2 CA2.2)
            nombres=nombres,
            apellidos=apellidos,
            rol=rol,
            **extra_campos,
        )
        usuario.set_password(password)
        usuario.save(using=self._db)
        return usuario

    def create_superuser(self, username, password, nombres, apellidos, **extra_campos):
        extra_campos.setdefault("is_staff", True)
        extra_campos.setdefault("is_superuser", True)
        rol_administrador = Rol.objects.get(nombre=Rol.ADMINISTRADOR)
        return self.create_user(
            username, password, nombres, apellidos, rol_administrador, **extra_campos
        )


class Usuario(AbstractBaseUser, PermissionsMixin):
    """Persona que usa el sistema, con uno de los tres perfiles (RF01 a RF04, ADR-18).

    Mismos campos que el usuario de Django del sistema de ingresos de mineral, para que una
    integración futura no obligue a transformar datos (RNF17). Sin correo: la contraseña la
    restablece el Administrador.

    `is_active` es el campo que usa la autenticación de Django; es lo que la documentación llama
    «activo»: no se duplica. La baja es siempre lógica (CU-01.2 CA2.3, RN19).
    """

    username = models.CharField(max_length=50, verbose_name="Nombre de usuario")
    nombres = models.CharField(max_length=100, verbose_name="Nombres")
    apellidos = models.CharField(max_length=100, verbose_name="Apellidos")
    rol = models.ForeignKey(
        Rol,
        on_delete=models.PROTECT,  # todo usuario tiene exactamente un perfil (RF02)
        db_index=False,  # el índice lleva el nombre del D07 (ix_usuario_rol), en Meta
        related_name="usuarios",
        verbose_name="Perfil",
    )
    # Por ejemplo, encargado de cocina para los pedidos semanales de víveres (RN21)
    cargo = models.CharField(max_length=80, null=True, blank=True, verbose_name="Cargo")

    is_active = models.BooleanField(default=True, db_default=True, verbose_name="Activo")
    is_staff = models.BooleanField(default=False, db_default=False)
    is_superuser = models.BooleanField(default=False, db_default=False)  # no da permisos aquí
    date_joined = models.DateTimeField(db_default=Now(), verbose_name="Fecha de registro")

    # Bloqueo por intentos fallidos (RNF22, CU-01.1 CA1.3). Solo los cambia el inicio de sesión.
    intentos_fallidos = models.SmallIntegerField(default=0, db_default=0, editable=False)
    bloqueado_hasta = models.DateTimeField(null=True, blank=True, editable=False)
    # Verdadero tras un restablecimiento: debe cambiarla al ingresar (CU-01.3 CA3.4)
    debe_cambiar_clave = models.BooleanField(default=False, db_default=False, editable=False)

    USERNAME_FIELD = "username"
    REQUIRED_FIELDS = ["nombres", "apellidos"]

    objects = UsuarioManager()

    class Meta:
        db_table = "usuario"
        verbose_name = "Usuario"
        verbose_name_plural = "Usuarios"
        ordering = ["username"]
        constraints = [
            models.UniqueConstraint(fields=["username"], name="uq_usuario_username"),
            models.CheckConstraint(
                condition=models.Q(intentos_fallidos__gte=0), name="ck_usuario_intentos_fallidos"
            ),
        ]
        indexes = [models.Index(fields=["rol"], name="ix_usuario_rol")]

    def __str__(self):
        return f"{self.nombres} {self.apellidos} ({self.username})"

    @property
    def nombre_completo(self):
        return f"{self.nombres} {self.apellidos}".strip()

    def tiene_rol(self, *nombres_de_rol):
        """Ejemplo: tiene_rol('OFICINA', 'ADMINISTRADOR') es verdadero para la Oficina."""
        return self.rol_id is not None and self.rol.nombre in nombres_de_rol
