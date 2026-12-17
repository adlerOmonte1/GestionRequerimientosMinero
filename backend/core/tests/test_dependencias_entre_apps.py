"""Cada app importa solo de las apps que permite el D08 §4.1.

Fuente: docs/arquitectura/estructura/estructura-monorepo.md, tabla «Dependencias entre apps».
Si esta prueba falla, se corrige el código o se registra un ADR; no se amplía la tabla en silencio.
"""

import ast
from pathlib import Path

import pytest

CARPETA_DE_LAS_APPS = Path(__file__).resolve().parents[2] / "apps"

# App -> apps del proyecto que puede importar (core siempre está permitido)
DEPENDENCIAS_PERMITIDAS: dict[str, set[str]] = {
    "cuentas": set(),
    "catalogos": set(),
    "pedidos": {"cuentas", "catalogos"},
    "atencion": {"pedidos"},
    "despachos": {"atencion", "mantenimiento", "catalogos"},  # vehículos y choferes (B8)
    "mantenimiento": {"catalogos"},
    "reportes": {"pedidos", "despachos", "mantenimiento"},
    "notificaciones": set(),  # se suscribe a eventos; nadie la importa
    "auditoria": set(),  # se suscribe a eventos; nadie la importa
}


def listar_apps_importadas_por(nombre_de_la_app: str) -> dict[str, str]:
    """Devuelve {app importada: archivo donde se importa}. Ejemplo: {'cuentas': 'services/x.py'}."""
    apps_importadas: dict[str, str] = {}
    carpeta = CARPETA_DE_LAS_APPS / nombre_de_la_app
    for archivo in carpeta.rglob("*.py"):
        arbol = ast.parse(archivo.read_text(encoding="utf-8"))
        for nodo in ast.walk(arbol):
            modulos: list[str] = []
            if isinstance(nodo, ast.Import):
                modulos = [alias.name for alias in nodo.names]
            elif isinstance(nodo, ast.ImportFrom) and nodo.module:
                modulos = [nodo.module]
            for modulo in modulos:
                partes = modulo.split(".")  # "apps.cuentas.models" -> ["apps", "cuentas", "models"]
                if len(partes) >= 2 and partes[0] == "apps" and partes[1] != nombre_de_la_app:
                    apps_importadas[partes[1]] = str(archivo.relative_to(carpeta))
    return apps_importadas


def test_la_tabla_cubre_todas_las_apps():
    apps_en_disco = {
        carpeta.name for carpeta in CARPETA_DE_LAS_APPS.iterdir() if (carpeta / "apps.py").exists()
    }

    assert apps_en_disco == set(DEPENDENCIAS_PERMITIDAS)


@pytest.mark.parametrize("nombre_de_la_app", sorted(DEPENDENCIAS_PERMITIDAS))
def test_la_app_solo_importa_lo_que_permite_el_d08(nombre_de_la_app):
    apps_importadas = listar_apps_importadas_por(nombre_de_la_app)
    permitidas = DEPENDENCIAS_PERMITIDAS[nombre_de_la_app]

    no_permitidas = {
        app: archivo for app, archivo in apps_importadas.items() if app not in permitidas
    }

    assert (
        no_permitidas == {}
    ), f"{nombre_de_la_app} importa apps no permitidas por el D08 §4.1: {no_permitidas}"
