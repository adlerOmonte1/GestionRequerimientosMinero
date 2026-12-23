"""Libros de Excel de los reportes y de las búsquedas (CU-10.3, RF53, openpyxl).

Una tabla es una lista de `Columna` y una lista de filas `{clave: valor}`. Las fechas y las
cantidades llegan como tales y quedan así en el archivo (CA3.2); las duraciones llegan en segundos
y se escriben en horas.
"""

from dataclasses import dataclass
from io import BytesIO

from django.http import HttpResponse
from django.utils import timezone
from openpyxl import Workbook
from openpyxl.cell.cell import ILLEGAL_CHARACTERS_RE
from openpyxl.styles import Font
from openpyxl.utils import get_column_letter

TEXTO = "texto"
ENTERO = "entero"
DECIMAL = "decimal"
PORCENTAJE = "porcentaje"
FECHA = "fecha"
FECHA_HORA = "fecha_hora"
DURACION = "duracion"

FORMATO_POR_TIPO = {
    ENTERO: "0",
    DECIMAL: "0.00",
    PORCENTAJE: "0.0",
    FECHA: "dd/mm/yyyy",
    FECHA_HORA: "dd/mm/yyyy hh:mm",
    DURACION: "0.00",
}
TIPO_DE_ARCHIVO = "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
ANCHO_MINIMO = 14
SEGUNDOS_POR_HORA = 3600


@dataclass(frozen=True)
class Columna:
    clave: str
    titulo: str
    tipo: str = TEXTO


def _escribir_titulo(columna: Columna) -> str:
    """'Lectura' de tipo duración → 'Lectura (horas)'."""
    if columna.tipo == DURACION:
        return f"{columna.titulo} (horas)"
    return columna.titulo


def _convertir_para_excel(contenido, tipo: str):
    """Segundos a horas; fecha y hora con zona a la hora de Lima, porque Excel no guarda zonas."""
    if contenido is None:
        return None
    if tipo == DURACION:
        return round(contenido / SEGUNDOS_POR_HORA, 2)
    if tipo == FECHA_HORA:
        return timezone.localtime(contenido).replace(tzinfo=None)
    return contenido


def _escribir_celda(celda, contenido, tipo: str) -> None:
    convertido = _convertir_para_excel(contenido, tipo)
    if isinstance(convertido, str):
        celda.value = ILLEGAL_CHARACTERS_RE.sub("", convertido)  # Excel rechaza esos caracteres
        celda.data_type = "s"  # un texto que empieza con «=» no se ejecuta como fórmula
        return
    celda.value = convertido
    if tipo in FORMATO_POR_TIPO:
        celda.number_format = FORMATO_POR_TIPO[tipo]


def crear_libro_de_excel(titulo_de_la_hoja: str, columnas: list[Columna], filas: list) -> bytes:
    """CU-10.3 CA3.3: sin filas, el archivo lleva solo los encabezados."""
    libro = Workbook()
    hoja = libro.active
    hoja.title = titulo_de_la_hoja[:31]  # Excel no admite más
    for posicion, columna in enumerate(columnas, start=1):
        celda = hoja.cell(row=1, column=posicion, value=_escribir_titulo(columna))
        celda.font = Font(bold=True)
        ancho = max(len(celda.value) + 4, ANCHO_MINIMO)
        hoja.column_dimensions[get_column_letter(posicion)].width = ancho
    for numero_de_fila, fila in enumerate(filas, start=2):
        for posicion, columna in enumerate(columnas, start=1):
            celda = hoja.cell(row=numero_de_fila, column=posicion)
            _escribir_celda(celda, fila.get(columna.clave), columna.tipo)
    archivo = BytesIO()
    libro.save(archivo)
    return archivo.getvalue()


def responder_con_excel(
    nombre_del_archivo: str, titulo_de_la_hoja: str, columnas: list[Columna], filas: list
) -> HttpResponse:
    """La descarga. `nombre_del_archivo` sin extensión: 'pedidos' → pedidos.xlsx."""
    contenido = crear_libro_de_excel(titulo_de_la_hoja, columnas, filas)
    respuesta = HttpResponse(contenido, content_type=TIPO_DE_ARCHIVO)
    respuesta["Content-Disposition"] = f'attachment; filename="{nombre_del_archivo}.xlsx"'
    return respuesta
