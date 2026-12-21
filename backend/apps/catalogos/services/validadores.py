"""Validaciones de formato de catalogos: nombres (CU-01.4), placas y DNI (CU-05.1) y valores de
parámetros (CU-01.6).

Se ejecutan en el servicio, antes de guardar, con independencia de lo que valide el formulario de
Angular. Lanzan `ValidacionNegocio` con el mensaje del criterio de aceptación.
"""

import re
from decimal import Decimal, InvalidOperation

from apps.catalogos.models import ParametroSistema
from common.excepciones import ValidacionNegocio

_PLACA = re.compile(r"^[A-Z0-9]{3,10}$")
_DNI = re.compile(r"^[0-9]{8}$")

MENSAJE_NOMBRE_OBLIGATORIO = "Escriba el nombre."
MENSAJE_PLACA_INVALIDA = "La placa debe tener de 3 a 10 letras o números, sin símbolos."
MENSAJE_DNI_INVALIDO = "El DNI debe tener 8 cifras."
MENSAJE_VALOR_VACIO = "Escriba un valor: no puede quedar vacío."
MENSAJE_ENTERO_INVALIDO = "El valor debe ser un número entero mayor que cero (por ejemplo, 30)."
MENSAJE_DECIMAL_INVALIDO = "El valor debe ser un número mayor que cero (por ejemplo, 1.5)."
MENSAJE_BOOLEANO_INVALIDO = "El valor debe ser «true» o «false»."


def limpiar_nombre(nombre: str) -> str:
    """CU-01.4 CA4.3. Un espacio entre palabras y ninguno en los extremos:
    '  Clavos   de 3 ' → 'Clavos de 3'."""
    nombre = " ".join((nombre or "").split())
    if not nombre:
        raise ValidacionNegocio(MENSAJE_NOMBRE_OBLIGATORIO, campo="nombre")
    return nombre


def normalizar_placa(placa: str) -> str:
    """Mayúsculas y sin espacios ni guiones, para reconocer la misma placa escrita de otra forma
    (CU-05.1 CA1.2): 'abc-123' y ' ab c 123 ' → 'ABC123'."""
    return re.sub(r"[\s-]", "", placa or "").upper()


def validar_placa(placa: str) -> str:
    """CU-05.1 CA1.2. De 3 a 10 letras o números una vez normalizada: 'abc-123' → 'ABC123'."""
    placa = normalizar_placa(placa)
    if not _PLACA.match(placa):
        raise ValidacionNegocio(MENSAJE_PLACA_INVALIDA, campo="placa")
    return placa


def validar_dni(dni: str | None) -> str | None:
    """CU-05.1 CA1.1. El DNI es opcional; si se escribe, son 8 cifras."""
    dni = (dni or "").strip()
    if not dni:
        return None
    if not _DNI.match(dni):
        raise ValidacionNegocio(MENSAJE_DNI_INVALIDO, campo="conductor.dni")
    return dni


def validar_valor_de_parametro(tipo_dato: str, texto_del_valor: str) -> str:
    """CU-01.6 CA6.2. Un valor vacío, cero o negativo se rechaza con un mensaje claro. Devuelve el
    valor listo para guardar: ('ENTERO', ' 45 ') → '45'; ('BOOLEANO', 'TRUE') → 'true'."""
    texto_del_valor = (texto_del_valor or "").strip()
    if not texto_del_valor:
        raise ValidacionNegocio(MENSAJE_VALOR_VACIO, campo="valor")
    if tipo_dato == ParametroSistema.ENTERO:
        if (
            not (texto_del_valor.isascii() and texto_del_valor.isdigit())
            or int(texto_del_valor) <= 0
        ):
            raise ValidacionNegocio(MENSAJE_ENTERO_INVALIDO, campo="valor")
        return str(int(texto_del_valor))
    if tipo_dato == ParametroSistema.DECIMAL:
        try:
            numero = Decimal(texto_del_valor)
        except InvalidOperation:
            numero = Decimal(0)
        if not numero.is_finite() or numero <= 0:
            raise ValidacionNegocio(MENSAJE_DECIMAL_INVALIDO, campo="valor")
        return texto_del_valor
    if tipo_dato == ParametroSistema.BOOLEANO:
        if texto_del_valor.lower() not in ("true", "false"):
            raise ValidacionNegocio(MENSAJE_BOOLEANO_INVALIDO, campo="valor")
        return texto_del_valor.lower()
    return texto_del_valor
