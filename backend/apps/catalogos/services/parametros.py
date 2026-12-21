"""Parámetros de operación · HU01 · CU-01.6 · RF50.

Secuencia: docs/modulos/M01-acceso-usuarios-catalogos/diagramas/secuencia/CU-01.6-*
"""

from decimal import Decimal

from django.db import transaction

from apps.catalogos.models import ParametroSistema
from apps.catalogos.repositories import ParametroRepositorio
from common.eventos import Accion, EventoDominio, PublicadorEventos, publicador_global
from common.reloj import Reloj, reloj_del_sistema

from .validadores import validar_valor_de_parametro


def leer_parametro(clave: str) -> int | Decimal | bool | str:
    """CU-01.6 CA6.1. El valor vigente, leído de la tabla en cada uso y con el tipo que declara:
    leer_parametro('plazo_alerta_urgente_min') → 30, y 45 después de cambiarlo a 45."""
    parametro = ParametroRepositorio.obtener_por_clave(clave)
    if parametro.tipo_dato == ParametroSistema.ENTERO:
        return int(parametro.valor)
    if parametro.tipo_dato == ParametroSistema.DECIMAL:
        return Decimal(parametro.valor)
    if parametro.tipo_dato == ParametroSistema.BOOLEANO:
        return parametro.valor == "true"
    return parametro.valor


def configurar_parametro(
    parametro: ParametroSistema,
    valor_nuevo: str,
    autor,
    *,
    publicador: PublicadorEventos = publicador_global,
    reloj: Reloj = reloj_del_sistema,
) -> ParametroSistema:
    """CU-01.6 CA6.1 a CA6.3. El Administrador cambia el valor. Vacío, cero o negativo se rechaza
    sin guardar nada; el cambio queda en la auditoría con el valor anterior y el nuevo. Si el
    valor es el mismo que ya tenía, no hay cambio que auditar."""
    valor_nuevo = validar_valor_de_parametro(parametro.tipo_dato, valor_nuevo)
    anterior = parametro.valor
    if valor_nuevo == anterior:
        return parametro
    with transaction.atomic():
        parametro.valor = valor_nuevo
        parametro.usuario_actualizacion = autor
        parametro.fecha_actualizacion = reloj.ahora()
        parametro.save(update_fields=["valor", "usuario_actualizacion", "fecha_actualizacion"])
        publicador.publicar(
            EventoDominio(
                nombre="ParametroModificado",
                accion=Accion.MODIFICAR,
                entidad="parametro_sistema",
                entidad_id=parametro.pk,
                usuario_id=autor.pk,
                # La clave va en los valores: `codigo_entidad` admite 20 caracteres y no le cabe.
                valores_anteriores={"parametro": parametro.clave, "valor": anterior},
                valores_nuevos={"parametro": parametro.clave, "valor": valor_nuevo},
            )
        )
    return parametro
