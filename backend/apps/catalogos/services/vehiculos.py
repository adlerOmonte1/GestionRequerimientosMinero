"""Casos de uso de vehículos · HU05 · CU-05.1 · RF27 (decisión B8).

Secuencia: docs/modulos/M04-despacho-traslado/diagramas/secuencia/CU-05.1-*

La Oficina registra el vehículo y su conductor habitual en una sola operación: se guardan los dos
o ninguno. El DNI y el teléfono del conductor son datos personales protegidos (RNF13): no viajan
en el evento de auditoría.
"""

from django.db import transaction

from apps.catalogos.models import Chofer, Vehiculo
from apps.catalogos.repositories import ChoferRepositorio, VehiculoRepositorio
from common.eventos import Accion, EventoDominio, PublicadorEventos, publicador_global
from common.excepciones import ValidacionNegocio

from .validadores import validar_dni, validar_placa

MENSAJE_PLACA_DUPLICADA = "Ya existe un vehículo con esa placa."
MENSAJE_PROPIETARIO_OBLIGATORIO = "Indique el propietario o la empresa del vehículo."
MENSAJE_DNI_DUPLICADO = "Ya existe un conductor con ese DNI."
MENSAJE_DATO_OBLIGATORIO = "Este dato es obligatorio."


def _texto(texto) -> str | None:
    return " ".join((texto or "").split()) or None


def _validar_conductor(conductor: dict) -> dict:
    limpio = {
        "nombres": _texto(conductor.get("nombres")),
        "apellidos": _texto(conductor.get("apellidos")),
        "dni": validar_dni(conductor.get("dni")),
        "telefono": _texto(conductor.get("telefono")),
    }
    for campo in ("nombres", "apellidos"):
        if limpio[campo] is None:
            raise ValidacionNegocio(MENSAJE_DATO_OBLIGATORIO, campo=f"conductor.{campo}")
    if limpio["dni"] and ChoferRepositorio.existe_dni(limpio["dni"]):
        raise ValidacionNegocio(MENSAJE_DNI_DUPLICADO, campo="conductor.dni")
    return limpio


def registrar_vehiculo(
    datos: dict, autor, *, publicador: PublicadorEventos = publicador_global
) -> Vehiculo:
    """CU-05.1 CA1.1 a CA1.3. `datos["tipo_vehiculo"]` llega como instancia vigente.

    CA1.1: el vehículo queda con su clase, que sale del tipo. CA1.2: la placa repetida, escrita
    con otras mayúsculas, espacios o guiones, se impide. CA1.3: si no es propio, exige propietario.
    """
    placa = validar_placa(datos["placa"])
    if VehiculoRepositorio.existe_placa(placa):
        raise ValidacionNegocio(MENSAJE_PLACA_DUPLICADA, campo="placa")
    propietario = _texto(datos.get("propietario"))
    if datos["titularidad"] != Vehiculo.PROPIO and propietario is None:
        raise ValidacionNegocio(MENSAJE_PROPIETARIO_OBLIGATORIO, campo="propietario")
    conductor = _validar_conductor(datos.get("conductor") or {})

    with transaction.atomic():
        chofer = Chofer.objects.create(**conductor)
        vehiculo = Vehiculo.objects.create(
            placa=placa,
            tipo_vehiculo=datos["tipo_vehiculo"],
            titularidad=datos["titularidad"],
            propietario=propietario,
            chofer_habitual=chofer,
            observacion=_texto(datos.get("observacion")),
        )
        publicador.publicar(
            EventoDominio(
                nombre="VehiculoRegistrado",
                accion=Accion.CREAR,
                entidad="vehiculo",
                entidad_id=vehiculo.pk,
                codigo_entidad=placa,
                usuario_id=autor.pk,
                valores_nuevos={
                    "placa": placa,
                    "tipo_vehiculo": vehiculo.tipo_vehiculo.nombre,
                    "clase": vehiculo.clase,
                    "titularidad": vehiculo.titularidad,
                    "propietario": propietario,
                    "conductor": chofer.nombre_completo,
                },
            )
        )
    return vehiculo
