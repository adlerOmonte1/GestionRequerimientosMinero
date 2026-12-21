"""Crea el primer Administrador del sistema.

Sin él no hay quién cree a los demás usuarios (CU-01.2 lo hace el Administrador).

Uso:
    python manage.py crear_administrador --username admin --nombres Ada --apellidos Lovelace
La contraseña se pide por pantalla (o con la variable CLAVE_ADMINISTRADOR, para automatizar).
"""

import os
from getpass import getpass

from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError
from django.core.management.base import BaseCommand, CommandError

from apps.cuentas.models import Rol, Usuario
from apps.cuentas.services.usuarios import (
    crear_primer_administrador,
    normalizar_username,
    validar_username,
)
from common.excepciones import ValidacionNegocio


class Command(BaseCommand):
    help = "Crea un usuario con el perfil Administrador."

    def add_arguments(self, parser):
        parser.add_argument("--username", required=True)
        parser.add_argument("--nombres", required=True)
        parser.add_argument("--apellidos", required=True)

    def handle(self, *args, **opciones):
        # 1. Datos
        username = normalizar_username(opciones["username"])
        try:
            validar_username(username)
        except ValidacionNegocio as error:
            raise CommandError(error.mensaje) from error
        if Usuario.objects.filter(username=username).exists():
            raise CommandError(f"El usuario «{username}» ya existe.")
        rol = Rol.objects.filter(nombre=Rol.ADMINISTRADOR).first()
        if rol is None:
            raise CommandError(
                "No existe el perfil ADMINISTRADOR: aplique las migraciones (make migrate)."
            )

        # 2. Contraseña, con la misma política que el resto del sistema (RNF10)
        clave = os.environ.get("CLAVE_ADMINISTRADOR") or getpass("Contraseña: ")
        try:
            validate_password(clave)
        except ValidationError as error:
            raise CommandError(" ".join(error.messages)) from error

        # 3. Creación
        crear_primer_administrador(rol, username, opciones["nombres"], opciones["apellidos"], clave)
        self.stdout.write(self.style.SUCCESS(f"Administrador «{username}» creado."))
