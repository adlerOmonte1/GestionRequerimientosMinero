"""Registrar un equipo de la unidad minera · HU07 · CU-07.1 CA1.2 · RF32."""

from django.db import transaction

from apps.mantenimiento.models import Equipo
from apps.mantenimiento.repositories import EquipoRepositorio
from common.eventos import Accion, EventoDominio, PublicadorEventos, publicador_global
from common.excepciones import ValidacionNegocio
from common.validadores import limpiar_texto

from .validadores import MENSAJE_CODIGO_REPETIDO, MENSAJE_SERIE_REPETIDA, MENSAJE_SIN_TIPO

CAMPOS_DE_TEXTO = ("marca", "modelo", "codigo_interno", "numero_serie")


def _exigir_identificadores_libres(campos: dict) -> None:
    """CA1.2: ni el código interno ni el número de serie se repiten."""
    codigo = campos["codigo_interno"]
    if codigo and EquipoRepositorio.existe_codigo_interno(codigo):
        raise ValidacionNegocio(MENSAJE_CODIGO_REPETIDO, campo="codigo_interno")
    numero = campos["numero_serie"]
    if numero and EquipoRepositorio.existe_numero_serie(numero):
        raise ValidacionNegocio(MENSAJE_SERIE_REPETIDA, campo="numero_serie")


def registrar_equipo(
    datos: dict, autor, *, publicador: PublicadorEventos = publicador_global
) -> Equipo:
    """HU07 CA1.2: el tipo es obligatorio; marca, modelo, código y serie, si se conocen."""
    if datos.get("tipo_equipo") is None:
        raise ValidacionNegocio(MENSAJE_SIN_TIPO, campo="tipo_equipo")
    campos = {}
    for campo in CAMPOS_DE_TEXTO:
        campos[campo] = limpiar_texto(datos.get(campo))
    with transaction.atomic():
        _exigir_identificadores_libres(campos)
        equipo = Equipo.objects.create(
            tipo_equipo=datos["tipo_equipo"], usuario_creacion=autor, **campos
        )
        publicador.publicar(
            EventoDominio(
                nombre="EquipoRegistrado",
                accion=Accion.CREAR,
                entidad="equipo",
                entidad_id=equipo.pk,
                codigo_entidad=campos["codigo_interno"],
                usuario_id=autor.pk,
                valores_nuevos={"nombre": equipo.nombre_visible},
            )
        )
    return equipo
