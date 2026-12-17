"""Valida la documentación, la trazabilidad y las skills del monorepo.

Comprobaciones (cada una con su grupo en la salida):

  enlaces       enlaces relativos rotos en cualquier .md
  mermaid       bloques ```mermaid sin un tipo de diagrama válido
  casos         cada CU está en la matriz y en el README de su módulo, con el mismo número de CA
  secuencias    cada CU tiene su diagrama de secuencia y este cita todos sus CA
  requerimientos los RF existen una sola vez, están en la tabla de RF y los cita algún CU
  modulos       cada módulo tiene README, AGENTS.md, hu.md y diagramas (índice y actividad)
  cifras        los totales coinciden con las cifras de control de docs/README.md
  generados     casos-de-uso.md y entidad-relacion.md están al día con su origen
  skills        cabecera, secciones obligatorias, catálogo y rutas citadas existentes
  agentes       las rutas citadas en los AGENTS.md existen

Uso: python3 scripts/docs/validar_docs.py   (desde cualquier carpeta)
Sale con código 1 si hay problemas.
"""
from __future__ import annotations

import glob
import importlib.util
import os
import re
import sys
from collections import defaultdict

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
DOCS = os.path.join(ROOT, 'docs')
MODULOS = os.path.join(DOCS, 'modulos')

LINK = re.compile(r'\]\(([^)\s#]+)(?:#[^)\s]*)?\)')
MERMAID = re.compile(r'```mermaid\n(.*?)```', re.S)
TIPOS_MERMAID = ('flowchart', 'graph', 'sequenceDiagram', 'stateDiagram-v2', 'stateDiagram',
                 'erDiagram', 'classDiagram')
CA = re.compile(r'^- \*\*(CA\d+\.\d+)\.\*\*', re.M)
RETIRADO = re.compile(r'^\| Estado \| Retirado \|', re.M)  # CU o RF retirado por decisión del usuario
SECCIONES_SKILL = ['## Meta', '## Cuándo usarla', '## Fuentes de verdad', '## Procedimiento',
                   '## Reglas', '## Lista de verificación', '## Skills relacionadas']
SECCIONES_SKILL_ALTERNAS = {'## Procedimiento': ['## 1.', '## Procedimiento']}

problemas: dict[str, list[str]] = defaultdict(list)


def leer(ruta: str) -> str:
    with open(ruta, encoding='utf-8') as f:
        return f.read()


def rel(ruta: str) -> str:
    return os.path.relpath(ruta, ROOT)


def archivos_md():
    for d, dirs, fs in os.walk(ROOT):
        dirs[:] = [x for x in dirs if x not in ('.git', 'node_modules', 'backend', 'frontend', '.venv')]
        for f in fs:
            if f.endswith('.md'):
                yield os.path.join(d, f)


# --- enlaces y mermaid --------------------------------------------------------

def revisar_enlaces_y_mermaid():
    for p in archivos_md():
        t = leer(p)
        sin_codigo = re.sub(r'```.*?```', '', t, flags=re.S)
        for m in LINK.finditer(sin_codigo):
            destino = m.group(1)
            if re.match(r'^[a-z]+:', destino):
                continue
            if not os.path.exists(os.path.normpath(os.path.join(os.path.dirname(p), destino))):
                problemas['enlaces'].append(f'{rel(p)}: enlace roto -> {destino}')
        for b in MERMAID.findall(t):
            primera = next((l.strip() for l in b.splitlines() if l.strip() and not l.strip().startswith('%%')), '')
            if not primera.startswith(TIPOS_MERMAID):
                problemas['mermaid'].append(f'{rel(p)}: bloque sin tipo válido ({primera[:30]})')


# --- casos de uso, secuencias, requerimientos ---------------------------------

def modulos():
    return sorted(d for d in os.listdir(MODULOS) if re.match(r'M\d\d-', d))


def revisar_trazabilidad():
    matriz = leer(os.path.join(DOCS, 'trazabilidad', 'matriz-hu-cu-rf.md'))
    tabla_rf = leer(os.path.join(DOCS, 'trazabilidad', 'requerimientos-funcionales.md'))
    total_cu = total_ca = 0
    rf_archivos: dict[str, list[str]] = defaultdict(list)
    rf_citados: set[str] = set()
    rf_retirados: set[str] = set()

    for m in modulos():
        base = os.path.join(MODULOS, m)
        for nombre in ('README.md', 'AGENTS.md', 'hu.md', 'diagramas/README.md', 'diagramas/actividad.md',
                       'casos-de-uso/README.md', 'requerimientos/README.md'):
            if not os.path.exists(os.path.join(base, nombre)):
                problemas['modulos'].append(f'{m}: falta {nombre}')

        for f in glob.glob(os.path.join(base, 'requerimientos', 'RF*.md')):
            rf_archivos[os.path.basename(f)[:-3]].append(m)
            if RETIRADO.search(leer(f)):
                rf_retirados.add(os.path.basename(f)[:-3])

        readme_cu = leer(os.path.join(base, 'casos-de-uso', 'README.md'))
        for cu_path in sorted(glob.glob(os.path.join(base, 'casos-de-uso', 'CU-*.md'))):
            archivo = os.path.basename(cu_path)
            codigo = re.match(r'(CU-\d+\.\d+)', archivo).group(1)
            t = leer(cu_path)
            cas = CA.findall(t)
            retirado = bool(RETIRADO.search(t))
            if retirado:
                cas = []
            else:
                total_cu += 1
            total_ca += len(cas)
            if not cas and not retirado:
                problemas['casos'].append(f'{codigo}: no tiene criterios de aceptación')

            fila = next((l for l in matriz.splitlines() if f'casos-de-uso/{archivo})' in l), None)
            if not fila:
                problemas['casos'].append(f'{codigo}: no está en trazabilidad/matriz-hu-cu-rf.md')
            else:
                n = re.search(r'\((\d+)\)', fila)
                if n and int(n.group(1)) != len(cas):
                    problemas['casos'].append(f'{codigo}: la matriz dice {n.group(1)} CA y el caso de uso tiene {len(cas)}')
            fila_readme = next((l for l in readme_cu.splitlines() if f']({archivo})' in l), None)
            if not fila_readme:
                problemas['casos'].append(f'{codigo}: no está en {m}/casos-de-uso/README.md')
            else:
                ultima = fila_readme.strip().strip('|').split('|')[-1].strip()
                if ultima.isdigit() and int(ultima) != len(cas):
                    problemas['casos'].append(f'{codigo}: el README del módulo dice {ultima} CA y el caso de uso tiene {len(cas)}')

            fila_rf = re.search(r'^\| Requerimientos \| ([^\n]+)\|$', t, re.M)
            if fila_rf:
                rf_citados.update(re.findall(r'RF\d\d', fila_rf.group(1)))

            seq = os.path.join(base, 'diagramas', 'secuencia', archivo)
            if retirado:
                if os.path.exists(seq):
                    problemas['secuencias'].append(f'{codigo}: está retirado y todavía tiene diagrama de secuencia')
                continue
            if not os.path.exists(seq):
                problemas['secuencias'].append(f'{codigo}: falta diagrama de secuencia ({rel(seq)})')
                continue
            st = leer(seq)
            cuerpo = '\n'.join(MERMAID.findall(st))
            faltan = [c for c in cas if not re.search(re.escape(c) + r'(?!\d)', cuerpo)]
            if faltan:
                problemas['secuencias'].append(f'{codigo}: el diagrama no cita {", ".join(faltan)}')
            sobran = sorted(set(re.findall(r'CA\d+\.\d+', cuerpo)) - set(cas))
            if sobran:
                problemas['secuencias'].append(f'{codigo}: el diagrama cita CA que el caso de uso no tiene: {", ".join(sobran)}')
            if f'](../../casos-de-uso/{archivo})' not in st:
                problemas['secuencias'].append(f'{codigo}: el diagrama no enlaza a su caso de uso')

        sec_dir = os.path.join(base, 'diagramas', 'secuencia')
        if os.path.isdir(sec_dir):
            for s in os.listdir(sec_dir):
                if not os.path.exists(os.path.join(base, 'casos-de-uso', s)):
                    problemas['secuencias'].append(f'{m}: secuencia sin caso de uso: {s}')

    for rf, mods in sorted(rf_archivos.items()):
        if len(mods) > 1:
            problemas['requerimientos'].append(f'{rf}: está en varios módulos ({", ".join(mods)})')
        if f'[{rf}]' not in tabla_rf:
            problemas['requerimientos'].append(f'{rf}: no está en trazabilidad/requerimientos-funcionales.md')
        if rf not in rf_citados and rf not in rf_retirados:
            problemas['requerimientos'].append(f'{rf}: ningún caso de uso lo cita en su fila «Requerimientos»')
    for rf in sorted(rf_citados - set(rf_archivos)):
        problemas['requerimientos'].append(f'{rf}: lo cita un caso de uso pero no tiene archivo')

    return total_cu, total_ca, len(rf_archivos) - len(rf_retirados)


def revisar_cifras(total_cu: int, total_ca: int, total_rf: int):
    t = leer(os.path.join(DOCS, 'README.md'))
    esperadas = {
        'funcionalidades': (r'(\d+) funcionalidades', total_cu),
        'criterios de aceptación': (r'(\d+) criterios de aceptación', total_ca),
        'requerimientos funcionales': (r'(\d+) requerimientos funcionales', total_rf),
        'diagramas de secuencia': (r'(\d+) diagramas de secuencia', total_cu),
    }
    for nombre, (patron, real) in esperadas.items():
        m = re.search(patron, t)
        if not m:
            problemas['cifras'].append(f'docs/README.md no declara «{nombre}»')
        elif int(m.group(1)) != real:
            problemas['cifras'].append(f'docs/README.md dice {m.group(1)} {nombre} y hay {real}')


# --- diagramas generados ------------------------------------------------------

def revisar_generados():
    for script, salida in [('generar_casos_de_uso.py', 'docs/diagramas/casos-de-uso.md'),
                           ('generar_er.py', 'docs/diagramas/entidad-relacion.md')]:
        ruta = os.path.join(ROOT, 'scripts', 'docs', script)
        spec = importlib.util.spec_from_file_location(script[:-3], ruta)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        actual = leer(os.path.join(ROOT, salida)) if os.path.exists(os.path.join(ROOT, salida)) else ''
        if mod.construir() != actual:
            problemas['generados'].append(f'{salida} no está al día: corre python3 scripts/docs/{script}')


# --- rutas citadas en skills y AGENTS.md --------------------------------------

PREFIJOS = ('docs/', 'skills/', 'scripts/', '.github/', 'AGENTS.md', 'README.md', 'CONTRIBUTING.md', '.env.example')
COMODINES = [(r'Mxx-\*', 'M*'), (r'Mxx-nombre', 'M*'), (r'Mxx', 'M*'), (r'CU-xx\.y-\*', 'CU-*'),
             (r'CU-xx\.y', 'CU-*'), (r'RFxx', 'RF*'), (r'ADR-NN-\*', 'ADR-*'), (r'D0x-\*', 'D0*'), (r'D0x', 'D0*')]


def ruta_existe(cita: str, base: str) -> bool:
    patron = cita.split(' ')[0].rstrip('.,:;)')
    for a, b in COMODINES:
        patron = re.sub(a, b, patron)
    if any(c in patron for c in '<>{}') or patron.endswith('.py)'):
        return True
    for raiz in (ROOT, base):
        if glob.glob(os.path.join(raiz, patron)):
            return True
    return False


def revisar_citas(ruta: str, grupo: str):
    t = leer(ruta)
    sin_bloques = re.sub(r'```.*?```', '', t, flags=re.S)
    base = os.path.dirname(ruta)
    for cita in re.findall(r'`([^`\n]+)`', sin_bloques):
        parece_archivo = re.search(r'\.[a-z]{2,4}\b|/$|\*', cita.split(' ')[0]) or cita.split(' ')[0] in PREFIJOS
        if cita.startswith(PREFIJOS) and parece_archivo and not ruta_existe(cita, base):
            problemas[grupo].append(f'{rel(ruta)}: cita una ruta que no existe -> {cita}')


def revisar_skills():
    carpeta = os.path.join(ROOT, 'skills')
    catalogo = leer(os.path.join(carpeta, 'README.md'))
    agentes = leer(os.path.join(ROOT, 'AGENTS.md'))
    for nombre in sorted(os.listdir(carpeta)):
        ruta = os.path.join(carpeta, nombre, 'SKILL.md')
        if not os.path.isdir(os.path.join(carpeta, nombre)):
            continue
        if not os.path.exists(ruta):
            problemas['skills'].append(f'skills/{nombre}: falta SKILL.md')
            continue
        t = leer(ruta)
        cab = re.match(r'---\nname: ([^\n]+)\ndescription: ([^\n]+)\n---\n', t)
        if not cab:
            problemas['skills'].append(f'skills/{nombre}: cabecera name/description inválida')
        else:
            if cab.group(1).strip() != nombre:
                problemas['skills'].append(f'skills/{nombre}: name «{cab.group(1)}» distinto de la carpeta')
            if 'Úsala' not in cab.group(2) or len(cab.group(2)) < 150:
                problemas['skills'].append(f'skills/{nombre}: description corta o sin «Úsala cuando…»')
        for sec in SECCIONES_SKILL:
            alternas = SECCIONES_SKILL_ALTERNAS.get(sec, [sec])
            if not any(a in t for a in alternas):
                problemas['skills'].append(f'skills/{nombre}: falta la sección «{sec}»')
        if f']({nombre}/SKILL.md)' not in catalogo:
            problemas['skills'].append(f'skills/{nombre}: no está en skills/README.md')
        if f'`{nombre}`' not in agentes:
            problemas['skills'].append(f'skills/{nombre}: no está en la lista de AGENTS.md')
        for otra in re.findall(r'`([a-z]+(?:-[a-z]+)+)`', t):
            if otra in ('select-for-update',):
                continue
            if os.path.isdir(os.path.join(carpeta, otra)) is False and re.search(r'skill', t[max(0, t.find(otra) - 80):t.find(otra)], re.I):
                problemas['skills'].append(f'skills/{nombre}: nombra la skill «{otra}», que no existe')
        revisar_citas(ruta, 'skills')
    revisar_citas(os.path.join(carpeta, 'README.md'), 'skills')


def revisar_agentes():
    revisar_citas(os.path.join(ROOT, 'AGENTS.md'), 'agentes')
    for m in modulos():
        p = os.path.join(MODULOS, m, 'AGENTS.md')
        if os.path.exists(p):
            revisar_citas(p, 'agentes')


def main() -> int:
    revisar_enlaces_y_mermaid()
    total_cu, total_ca, total_rf = revisar_trazabilidad()
    revisar_cifras(total_cu, total_ca, total_rf)
    revisar_generados()
    revisar_skills()
    revisar_agentes()

    total = 0
    for grupo in ('enlaces', 'mermaid', 'casos', 'secuencias', 'requerimientos', 'modulos', 'cifras',
                  'generados', 'skills', 'agentes'):
        lista = problemas.get(grupo, [])
        total += len(lista)
        estado = 'OK' if not lista else f'{len(lista)} problema(s)'
        print(f'[{grupo}] {estado}')
        for p in lista:
            print(f'   - {p}')
    print(f'\nCasos de uso: {total_cu} · Criterios: {total_ca} · RF: {total_rf}')
    print(f'{total} problema(s)')
    return 1 if total else 0


if __name__ == '__main__':
    sys.exit(main())
