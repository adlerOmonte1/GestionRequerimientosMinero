#!/usr/bin/env python3
"""Comprueba con reglas mecánicas lo que pide la skill `codigo-legible` (skills/codigo-legible/SKILL.md).

No reemplaza la revisión de una persona: solo atrapa lo que se puede decidir leyendo el código, para que
una violación rompa `make check` y no dependa de que alguien se acuerde. Corre sin Docker ni dependencias:

    python3 scripts/dev/validar_legibilidad.py            # revisa backend/ y frontend/src/app/
    python3 scripts/dev/validar_legibilidad.py --resumen  # además, cuenta las violaciones por regla

Reglas (número de la skill entre paréntesis):
  nombre       (R2)  Nombres que no se usan solos: cargar, datos, data, procesar… y letras sueltas.
  formula      (R4)  `reduce`, `flatMap` y ternarios anidados.
  plantilla    (R5)  Plantillas .html con `?.`, `??`, ternarios, `||`, `&&`, operaciones o textos armados.
  vista        (R5)  Acciones de DRF con más de 3 líneas de lógica.
  tamano       (R11) Funciones de más de 30 líneas; clases .ts de más de 250; plantillas de más de 120.
  orden        (R3)  Casos de uso sin docstring de trazabilidad o sin los bloques numerados.
  prueba       (R10) Pruebas de criterio (test_huNN_caN_N_…) sin el criterio como docstring.
"""

import ast
import re
import sys
from collections import Counter
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]
CARPETAS_BACKEND = [RAIZ / "backend" / "apps", RAIZ / "backend" / "common"]
CARPETA_FRONTEND = RAIZ / "frontend" / "src" / "app"

NOMBRES_PROHIBIDOS = {
    "cargar", "datos", "data", "info", "res", "resp", "obj", "valor", "procesar",
    "manejar", "hacer", "aux", "tmp", "temp", "actualizar",
}  # fmt: skip
LARGO_MAXIMO_DE_FUNCION = 30
LARGO_MAXIMO_DE_CLASE_TS = 250
LARGO_MAXIMO_DE_PLANTILLA = 120
LINEAS_DE_LOGICA_DE_UNA_VISTA = 5
ACCIONES_DE_UNA_VISTA = {"list", "create", "retrieve", "partial_update", "update", "destroy"}


class Violaciones:
    def __init__(self) -> None:
        self.lista: list[tuple[str, str, int, str]] = []

    def agregar(self, regla: str, archivo: Path, linea: int, mensaje: str) -> None:
        self.lista.append((regla, str(archivo.relative_to(RAIZ)), linea, mensaje))


# --------------------------------------------------------------------------------------------
# Backend (Python)
# --------------------------------------------------------------------------------------------
def archivos_python() -> list[Path]:
    archivos = []
    for carpeta in CARPETAS_BACKEND:
        for archivo in sorted(carpeta.rglob("*.py")):
            if "migrations" in archivo.parts or archivo.name == "__init__.py":
                continue
            if "accounts" in archivo.parts:
                continue  # copia de referencia de la tesis, no es código de este proyecto
            archivos.append(archivo)
    return archivos


def revisar_python(archivo: Path, violaciones: Violaciones) -> None:
    arbol = ast.parse(archivo.read_text(encoding="utf-8"))
    es_prueba = "tests" in archivo.parts
    revisar_nombres_python(arbol, archivo, violaciones)
    revisar_formulas_python(arbol, archivo, violaciones)
    if es_prueba:
        revisar_docstrings_de_pruebas(arbol, archivo, violaciones)
        return
    if "services" in archivo.parts:
        # Los servicios son funciones por tema y pueden ser largas si se leen de corrido (ADR-19)
        revisar_servicio(arbol, archivo, violaciones)
    else:
        revisar_tamano_python(arbol, archivo, violaciones)
    if "views" in archivo.parts:
        revisar_vistas(arbol, archivo, violaciones)


def es_nombre_prohibido(nombre: str) -> bool:
    es_letra_suelta = len(nombre) == 1 and nombre.islower()  # `T` de un TypeVar es la convención de Python
    return nombre in NOMBRES_PROHIBIDOS or es_letra_suelta


def revisar_nombres_python(arbol: ast.AST, archivo: Path, violaciones: Violaciones) -> None:
    for nodo in ast.walk(arbol):
        nombre, linea = None, getattr(nodo, "lineno", 0)
        if isinstance(nodo, ast.FunctionDef | ast.AsyncFunctionDef):
            nombre = nodo.name
        elif isinstance(nodo, ast.arg):
            nombre = nodo.arg
        elif isinstance(nodo, ast.Name) and isinstance(nodo.ctx, ast.Store):
            nombre = nodo.id
        es_parametro_publico_de_la_api = nombre == "q" and archivo.name == "filters.py"  # ?q= del listado
        es_columna_del_d07 = nombre == "valor" and bool({"models", "serializers"} & set(archivo.parts))  # parametro_sistema.valor
        # Estilo de la tesis minera (ADR-20): `datos` son los datos ya validados por el serializer
        es_entrada_del_servicio = nombre == "datos" and isinstance(nodo, ast.arg) and "services" in archivo.parts
        es_secuencia_de_fabrica = nombre == "n" and archivo.name == "factories.py"  # factory.Sequence(lambda n: ...)
        excepciones = (es_parametro_publico_de_la_api, es_columna_del_d07, es_entrada_del_servicio, es_secuencia_de_fabrica)
        if nombre and es_nombre_prohibido(nombre) and not any(excepciones):
            violaciones.agregar("nombre", archivo, linea, f"«{nombre}» no dice qué es (skill R2)")


def revisar_formulas_python(arbol: ast.AST, archivo: Path, violaciones: Violaciones) -> None:
    for nodo in ast.walk(arbol):
        if isinstance(nodo, ast.Name) and nodo.id == "reduce":
            violaciones.agregar("formula", archivo, nodo.lineno, "`reduce` no se usa (R4)")
        if isinstance(nodo, ast.IfExp) and any(isinstance(h, ast.IfExp) for h in (nodo.body, nodo.orelse)):
            violaciones.agregar("formula", archivo, nodo.lineno, "ternario anidado (R4)")


def revisar_tamano_python(arbol: ast.AST, archivo: Path, violaciones: Violaciones) -> None:
    for nodo in ast.walk(arbol):
        if isinstance(nodo, ast.FunctionDef | ast.AsyncFunctionDef):
            largo = nodo.end_lineno - nodo.lineno + 1
            if largo > LARGO_MAXIMO_DE_FUNCION:
                violaciones.agregar("tamano", archivo, nodo.lineno, f"{nodo.name}() tiene {largo} líneas (R11)")


def lineas_de_logica(funcion: ast.FunctionDef) -> int:
    """Instrucciones del cuerpo, sin el docstring."""
    cuerpo = funcion.body
    if cuerpo and isinstance(cuerpo[0], ast.Expr) and isinstance(cuerpo[0].value, ast.Constant):
        cuerpo = cuerpo[1:]
    return len(cuerpo)


def es_accion_de_vista(funcion: ast.FunctionDef) -> bool:
    decorada_como_accion = any(
        "action" in ast.unparse(decorador) for decorador in funcion.decorator_list
    )
    return decorada_como_accion or funcion.name in ACCIONES_DE_UNA_VISTA


def revisar_vistas(arbol: ast.AST, archivo: Path, violaciones: Violaciones) -> None:
    for nodo in ast.walk(arbol):
        if isinstance(nodo, ast.FunctionDef) and es_accion_de_vista(nodo):
            cantidad = lineas_de_logica(nodo)
            if cantidad > LINEAS_DE_LOGICA_DE_UNA_VISTA:
                mensaje = f"{nodo.name}() tiene {cantidad} líneas de lógica; el máximo es 5 (R5)"
                violaciones.agregar("vista", archivo, nodo.lineno, mensaje)


def revisar_servicio(arbol: ast.AST, archivo: Path, violaciones: Violaciones) -> None:
    """Cada función pública del servicio cita su historia o caso de uso en el docstring (R3, R8)."""
    for nodo in arbol.body:
        es_publica = isinstance(nodo, ast.FunctionDef) and not nodo.name.startswith("_")
        if es_publica and not re.search(r"HU\d+|CU-\d", ast.get_docstring(nodo) or ""):
            violaciones.agregar("orden", archivo, nodo.lineno, f"{nodo.name}(): falta la trazabilidad en el docstring (R3)")
    if not re.search(r"HU\d+|CU-\d", ast.get_docstring(arbol) or ""):
        violaciones.agregar("orden", archivo, 1, "el archivo del servicio no cita su HU o CU (R3)")


def revisar_docstrings_de_pruebas(arbol: ast.AST, archivo: Path, violaciones: Violaciones) -> None:
    for nodo in ast.walk(arbol):
        es_de_criterio = isinstance(nodo, ast.FunctionDef) and re.match(r"test_hu\d+_ca\d+_\d+_", nodo.name)
        if es_de_criterio and not ast.get_docstring(nodo):
            violaciones.agregar("prueba", archivo, nodo.lineno, f"{nodo.name}: falta el criterio como docstring (R10)")


# --------------------------------------------------------------------------------------------
# Frontend (TypeScript y plantillas)
# --------------------------------------------------------------------------------------------
def revisar_frontend(violaciones: Violaciones) -> None:
    for archivo in sorted(CARPETA_FRONTEND.rglob("*.ts")):
        revisar_typescript(archivo, violaciones)
    for archivo in sorted(CARPETA_FRONTEND.rglob("*.html")):
        revisar_plantilla(archivo, violaciones)


def revisar_typescript(archivo: Path, violaciones: Violaciones) -> None:
    lineas = archivo.read_text(encoding="utf-8").splitlines()
    es_prueba = archivo.name.endswith(".spec.ts")
    if not es_prueba and len(lineas) > LARGO_MAXIMO_DE_CLASE_TS:
        violaciones.agregar("tamano", archivo, 1, f"{len(lineas)} líneas; el máximo es {LARGO_MAXIMO_DE_CLASE_TS} (R11)")
    for numero, linea in enumerate(lineas, start=1):
        sin_comentario = linea.split("//")[0]
        revisar_nombres_typescript(archivo, numero, sin_comentario, violaciones)
        if re.search(r"\.(reduce|flatMap)\(", sin_comentario):
            violaciones.agregar("formula", archivo, numero, "`reduce` y `flatMap` no se usan (R4)")


def revisar_nombres_typescript(archivo: Path, numero: int, linea: str, violaciones: Violaciones) -> None:
    patrones = [
        (r"\b(?:const|let|private|protected|readonly)\s+(?:readonly\s+)?(\w+)\s*[=:]", "variable o campo"),
        (r"^\s*(?:private |protected |async )*(\w+)\s*\([^)]*\)\s*(?::[^{]+)?\{", "método"),
        (r"\(\s*(\w)\s*\)\s*=>|\b(\w)\s*=>", "parámetro de flecha"),
    ]
    for patron, tipo in patrones:
        for coincidencia in re.finditer(patron, linea):
            nombre = next(grupo for grupo in coincidencia.groups() if grupo)
            if nombre in {"if", "for", "while", "switch", "catch", "constructor", "function"}:
                continue
            if es_nombre_prohibido(nombre):
                violaciones.agregar("nombre", archivo, numero, f"{tipo} «{nombre}» no dice qué es (R2)")


CHAR_TERNARIO = re.compile(r"\?(?![.?])[^:]*:")


def expresiones_de_una_plantilla(texto: str) -> list[tuple[int, str, str]]:
    """(línea, tipo, expresión) de lo que la plantilla evalúa."""
    patrones = [
        ("interpolación", r"\{\{(.*?)\}\}"),
        ("@if", r"@(?:else )?if\s*\((.*)\)\s*(?:;[^)]*)?\{"),
        ("enlace", r'\s\[[\w.\-]+\]="([^"]*)"'),
    ]
    encontradas = []
    for numero, linea in enumerate(texto.splitlines(), start=1):
        for tipo, patron in patrones:
            for coincidencia in re.finditer(patron, linea):
                encontradas.append((numero, tipo, coincidencia.group(1)))
    return encontradas


def sin_textos_entre_comillas(expresion: str) -> str:
    return re.sub(r"'[^']*'|\"[^\"]*\"", "''", expresion)


def revisar_plantilla(archivo: Path, violaciones: Violaciones) -> None:
    texto = archivo.read_text(encoding="utf-8")
    if len(texto.splitlines()) > LARGO_MAXIMO_DE_PLANTILLA:
        violaciones.agregar("tamano", archivo, 1, f"plantilla de más de {LARGO_MAXIMO_DE_PLANTILLA} líneas (R11)")
    for numero, tipo, expresion in expresiones_de_una_plantilla(texto):
        limpia = sin_textos_entre_comillas(expresion.split("|")[0] if tipo == "interpolación" else expresion)
        for descripcion, patron in [
            ("`?.`", r"\?\."), ("`??`", r"\?\?"), ("ternario", CHAR_TERNARIO.pattern),
            ("`||`", r"\|\|"), ("`&&`", r"&&"), ("operación aritmética", r"\s[+*/]\s|\s-\s"),
        ]:  # fmt: skip
            if re.search(patron, limpia):
                violaciones.agregar("plantilla", archivo, numero, f"{descripcion} en {tipo}: «{expresion.strip()}» (R5)")


# --------------------------------------------------------------------------------------------
def main() -> int:
    violaciones = Violaciones()
    for archivo in archivos_python():
        revisar_python(archivo, violaciones)
    revisar_frontend(violaciones)

    for regla, archivo, linea, mensaje in violaciones.lista:
        print(f"{archivo}:{linea}: [{regla}] {mensaje}")
    if "--resumen" in sys.argv:
        for regla, cantidad in sorted(Counter(v[0] for v in violaciones.lista).items()):
            print(f"  {regla}: {cantidad}")
    print(f"\nLegibilidad: {len(violaciones.lista)} problema(s)")
    return 1 if violaciones.lista else 0


if __name__ == "__main__":
    sys.exit(main())
