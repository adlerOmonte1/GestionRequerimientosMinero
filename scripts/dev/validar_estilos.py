#!/usr/bin/env python3
"""Revisión de estilos del frontend: un solo sistema visual y ninguna pantalla con estilos propios.

Adaptado de `scripts/validar_estilos.py` de la tesis LogisticaMinera (ADR-21). Lo corre
`make legibilidad`. Reglas de la skill `codigo-legible` (Regla 7) y de su guía
`skills/codigo-legible/references/sistema-visual.md`:

  1. Un componente se escribe en archivos separados: nada de `template:` ni `styles:` dentro del `.ts`.
  2. Las pantallas no tienen estilos propios: en `features/` no hay `.scss` ni `styleUrl`, y ninguna
     plantilla lleva `style="…"` ni `[style.…]`. Lo que necesitan es una clase de
     `src/styles/componentes/`.
  3. En los `.scss` de las piezas reutilizables (`core/`, `shared/`) y en `src/styles/componentes/`,
     nada escrito a mano fuera del sistema visual:
       - colores (`#1c1a17`, `rgb(…)`): se usa `var(--label)`;
       - `font-family`: la tipografía es global;
       - `::ng-deep` y `!important`: se usa una clase global (solo `src/styles/componentes/` los usa,
         para ganarle a un estilo que Material escribe en línea, con su comentario);
       - tamaños de letra y radios fijos (`font-size: 13px`, `border-radius: 14px`): `var(--letra-…)`
         y `var(--radio-…)`;
       - `@media` con píxeles: `@include telefono { … }`;
       - `@use` de un parcial que emite CSS: un componente solo importa `puntos-de-corte`.

Sale con código 1 si encuentra algo y lista cada hallazgo con archivo y línea. Sin dependencias:
solo la biblioteca estándar, como `validar_docs.py`.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]
CODIGO = RAIZ / "frontend" / "src" / "app"
FEATURES = CODIGO / "features"
PIEZAS_COMUNES = RAIZ / "frontend" / "src" / "styles" / "componentes"

# 1. Reglas de los valores escritos a mano: (nombre, patrón, qué se usa en su lugar)
REGLAS_DE_VALORES = [
    ("color escrito a mano", re.compile(r"#[0-9a-fA-F]{3,8}\b|\b(?:rgba?|hsla?)\("), "una variable de color, por ejemplo var(--label)"),
    ("font-family escrito a mano", re.compile(r"\bfont-family\s*:"), "la tipografía global"),
    ("@media con píxeles", re.compile(r"@media[^{]*\d\s*px"), "@include telefono (o barra-compacta, columnas-apiladas)"),
    ("::ng-deep", re.compile(r"::ng-deep"), "una clase global en src/styles/componentes/"),
    ("!important", re.compile(r"!\s*important"), "una clase global en src/styles/componentes/"),
    ("tamaño de letra fijo", re.compile(r"\bfont-size\s*:\s*[\d.]+\s*(?:px|rem|em)\b"), "var(--letra-pequena), var(--letra-base)…"),
    ("tamaño de letra fijo en font", re.compile(r"\bfont\s*:[^;{]*?\b[\d.]+\s*(?:px|rem|em)\b"), "font: 600 var(--letra-subtitulo) var(--font-d)"),
    ("radio fijo", re.compile(r"\bborder-radius\s*:\s*[\d.]+\s*(?:px|rem|em)\b"), "var(--radio-…)"),
    ("@use de un parcial que emite CSS", re.compile(r"@use\s+['\"](?!puntos-de-corte['\"]|sass:)"), "@use 'puntos-de-corte' as *; los tokens se leen con var(--…)"),
]

# 2. Reglas de la forma de los componentes
PLANTILLA_O_ESTILOS_EN_EL_TS = re.compile(r"^\s*(?:template|styles)\s*:")
HOJA_DE_ESTILOS_EN_EL_TS = re.compile(r"^\s*styleUrls?\s*:")
# `[style.--columnas]="3"` sí se permite: no escribe un estilo, le pasa un número a la hoja de estilos.
ATRIBUTO_STYLE = re.compile(r"(?:\s|^)(?:style\s*=|\[style(?:\.(?!--)|\]))")
# Solo las piezas comunes de `src/styles/componentes/` pueden ganarle a Material con `!important`:
# es el lugar de las excepciones, cada una con su comentario.
REGLAS_QUE_SE_PERMITEN_EN_LAS_PIEZAS_COMUNES = {"!important", "::ng-deep"}


def quitar_comentarios(texto: str) -> str:
    """Borra los comentarios `/* … */` y `// …` sin mover los números de línea."""

    def reemplazar_por_saltos(coincidencia: re.Match[str]) -> str:
        return "\n" * coincidencia.group(0).count("\n")

    sin_bloques = re.sub(r"/\*.*?\*/", reemplazar_por_saltos, texto, flags=re.DOTALL)
    return re.sub(r"(?<![:\"'(])//[^\n]*", "", sin_bloques)


def es_de_una_pantalla(archivo: Path) -> bool:
    """`features/auth/pages/login/login.page.ts` → True; `shared/components/…` → False."""
    return FEATURES in archivo.parents


def revisar_componente_ts(archivo: Path) -> list[str]:
    """Regla 1 en todo `src/app`, y `styleUrl` prohibido en `features/` (regla 2)."""
    hallazgos: list[str] = []
    for numero, linea in enumerate(archivo.read_text(encoding="utf-8").splitlines(), start=1):
        if PLANTILLA_O_ESTILOS_EN_EL_TS.search(linea):
            hallazgos.append(f"{numero}: plantilla o estilos dentro del .ts. Usa templateUrl y un .html aparte")
        if es_de_una_pantalla(archivo) and HOJA_DE_ESTILOS_EN_EL_TS.search(linea):
            hallazgos.append(f"{numero}: una pantalla no tiene estilos propios. Usa una clase de src/styles/componentes/")
    return hallazgos


def revisar_plantilla(archivo: Path) -> list[str]:
    """Ningún `.html` lleva `style="…"` ni `[style.…]`: el estilo vive en una clase."""
    hallazgos: list[str] = []
    for numero, linea in enumerate(archivo.read_text(encoding="utf-8").splitlines(), start=1):
        if ATRIBUTO_STYLE.search(linea):
            hallazgos.append(f"{numero}: atributo style en la plantilla. Usa una clase de src/styles/componentes/")
    return hallazgos


def revisar_hoja_de_estilos(archivo: Path) -> list[str]:
    """Regla 2 (un `.scss` dentro de `features/`) y regla 3 (valores escritos a mano)."""
    if es_de_una_pantalla(archivo):
        return ["1: una pantalla no tiene estilos propios. Mueve la regla a src/styles/componentes/"]
    hallazgos: list[str] = []
    texto = quitar_comentarios(archivo.read_text(encoding="utf-8"))
    for numero, linea in enumerate(texto.splitlines(), start=1):
        for nombre, patron, en_su_lugar in REGLAS_DE_VALORES:
            if PIEZAS_COMUNES in archivo.parents and nombre in REGLAS_QUE_SE_PERMITEN_EN_LAS_PIEZAS_COMUNES:
                continue
            if patron.search(linea):
                hallazgos.append(f"{numero}: {nombre}. Usa {en_su_lugar}")
    return hallazgos


def archivos_a_revisar() -> list[tuple[Path, list[str]]]:
    """Cada archivo del frontend con sus hallazgos, en orden alfabético."""
    revisados: list[tuple[Path, list[str]]] = []
    for archivo in sorted(CODIGO.rglob("*.ts")):
        if archivo.name.endswith(".spec.ts"):
            continue  # una prueba puede declarar un componente de ayuda con su plantilla
        revisados.append((archivo, revisar_componente_ts(archivo)))
    for archivo in sorted(CODIGO.rglob("*.html")):
        revisados.append((archivo, revisar_plantilla(archivo)))
    for archivo in sorted([*CODIGO.rglob("*.scss"), *PIEZAS_COMUNES.glob("*.scss")]):
        revisados.append((archivo, revisar_hoja_de_estilos(archivo)))
    return revisados


def main() -> int:
    cantidad = 0
    for archivo, hallazgos in archivos_a_revisar():
        for hallazgo in hallazgos:
            cantidad += 1
            print(f"{archivo.relative_to(RAIZ)}:{hallazgo}.")
    if cantidad:
        print(f"\n{cantidad} hallazgo(s) de estilo en el frontend.")
        return 1
    print("Estilos: 0 hallazgos en el frontend.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
