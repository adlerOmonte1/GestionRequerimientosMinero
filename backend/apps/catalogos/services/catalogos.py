"""Casos de uso de los catálogos base · HU01 · CU-01.4 · RF48 (y CU-07.5 para los talleres).

Secuencia: docs/modulos/M01-acceso-usuarios-catalogos/diagramas/secuencia/CU-01.4-*

Los ocho catálogos (unidades de medida, categorías, ítems, motivos de no envío, frentes, tipos de
equipo, tipos de vehículo y talleres) tienen las mismas reglas: el nombre no se repite aunque
cambien mayúsculas, tildes o espacios (CA4.3), y un valor nunca se borra, solo se desactiva
(CA4.4, RN19). Por eso comparten estas cuatro funciones; la vista de cada catálogo les pasa su
repositorio. Lo propio de cada uno (grupo, clase, teléfono…) llega ya validado por su serializer.
"""

from django.db import transaction

from common.eventos import PublicadorEventos, publicador_global
from common.excepciones import ValidacionNegocio

from ._eventos import cambiar_estado, registrar_creacion, registrar_edicion
from .validadores import limpiar_nombre

MENSAJE_NOMBRE_DUPLICADO = "Ya existe un valor con ese nombre en {catalogo}."
MENSAJE_YA_DESACTIVADO = "El valor ya está desactivado."
MENSAJE_YA_ACTIVO = "El valor ya está activo."


def _validar_nombre(repositorio, nombre: str, *, excluir_id=None) -> str:
    nombre = limpiar_nombre(nombre)
    if repositorio.existe_nombre(nombre, excluir_id=excluir_id):
        catalogo = repositorio.modelo._meta.verbose_name_plural.lower()
        raise ValidacionNegocio(MENSAJE_NOMBRE_DUPLICADO.format(catalogo=catalogo), campo="nombre")
    return nombre


def _datos(registro, campos) -> dict:
    """Lo que se audita del valor. Una referencia a otro catálogo se guarda por su id."""
    auditados = {"nombre": registro.nombre}
    for campo in campos:
        dato = getattr(registro, campo)
        auditados[campo] = dato.pk if hasattr(dato, "pk") else dato
    return auditados


def crear_valor(
    repositorio, datos: dict, autor, *, publicador: PublicadorEventos = publicador_global
):
    """CU-01.4 CA4.2 y CA4.3 (CU-07.5 CA5.1 y CA5.3 en talleres). Agrega un valor activo.

    Ejemplo: crear_valor(FrenteAreaRepositorio, {'nombre': 'Laboratorio'}, administrador).
    """
    nombre = _validar_nombre(repositorio, datos.get("nombre"))
    otros_campos = {campo: dato for campo, dato in datos.items() if campo != "nombre"}
    with transaction.atomic():
        registro = repositorio.modelo(nombre=nombre, **otros_campos)
        registro.save()
        nuevos = {**_datos(registro, otros_campos), "activo": True}
        registrar_creacion(registro, autor, nuevos, publicador)
    return registro


def actualizar_valor(repositorio, registro, datos: dict, autor, *, publicador=publicador_global):
    """CU-01.4 CA4.2 y CA4.3. Cambia el nombre u otros datos; el evento lleva solo lo que cambió.

    Corregir las mayúsculas del propio valor está permitido: él mismo no cuenta como repetido.
    """
    campos = [campo for campo in datos if campo != "nombre"]
    antes = _datos(registro, campos)
    if "nombre" in datos:
        registro.nombre = _validar_nombre(repositorio, datos["nombre"], excluir_id=registro.pk)
    for campo in campos:
        setattr(registro, campo, datos[campo])
    with transaction.atomic():
        registro.save()
        registrar_edicion(registro, autor, antes, _datos(registro, campos), publicador)
    return registro


def desactivar_valor(registro, autor, *, publicador: PublicadorEventos = publicador_global):
    """CU-01.4 CA4.2 y CA4.4 · CU-01.5 CA5.3. Deja de ofrecerse en los formularios; los registros
    que ya lo usan lo conservan. Nunca se elimina (RN19)."""
    if not registro.activo:
        raise ValidacionNegocio(MENSAJE_YA_DESACTIVADO)
    with transaction.atomic():
        cambiar_estado(registro, autor, False, publicador)
    return registro


def activar_valor(registro, autor, *, publicador: PublicadorEventos = publicador_global):
    """CU-01.4 CA4.2. Vuelve a ofrecerse en los formularios."""
    if registro.activo:
        raise ValidacionNegocio(MENSAJE_YA_ACTIVO)
    with transaction.atomic():
        cambiar_estado(registro, autor, True, publicador)
    return registro
