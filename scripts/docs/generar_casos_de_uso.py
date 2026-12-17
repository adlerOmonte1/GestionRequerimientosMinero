"""Genera docs/diagramas/casos-de-uso.md: un diagrama de casos de uso de todo el sistema,
armado desde el título y el actor de cada docs/modulos/Mxx-*/casos-de-uso/CU-*.md.

Uso: python3 scripts/docs/generar_casos_de_uso.py
"""
import os
import re

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
MODULOS = os.path.join(ROOT, 'docs', 'modulos')
SALIDA = os.path.join(ROOT, 'docs', 'diagramas', 'casos-de-uso.md')

ACTORES = {
    'usuario del sistema': ('USR', 'Usuario del sistema'),
    'Personal de Unidad Minera': ('MINA', 'Personal de Unidad Minera'),
    'Personal de Oficina': ('OFI', 'Personal de Oficina'),
    'Administrador': ('ADM', 'Administrador'),
}


def leer():
    modulos = []
    for m in sorted(os.listdir(MODULOS)):
        cu_dir = os.path.join(MODULOS, m, 'casos-de-uso')
        if not os.path.isdir(cu_dir):
            continue
        readme = open(os.path.join(MODULOS, m, 'README.md'), encoding='utf-8').readline()
        titulo_mod = readme.lstrip('# ').strip()
        casos = []
        for f in sorted(os.listdir(cu_dir)):
            if not f.startswith('CU-'):
                continue
            t = open(os.path.join(cu_dir, f), encoding='utf-8').read()
            if re.search(r'^\| Estado \| Retirado \|', t, re.M):
                continue  # retirado por decisión del usuario: no se dibuja
            codigo, _, nombre = t.splitlines()[0].lstrip('# ').partition(' · ')
            actor = re.search(r'^\| Actor \| ([^|]+)\|', t, re.M).group(1).strip()
            casos.append((codigo, nombre, actor, f'../modulos/{m}/casos-de-uso/{f}'))
        modulos.append((m, titulo_mod, casos))
    return modulos


def construir():
    modulos = leer()
    l = ['flowchart TB']
    for clave, (id_, nombre) in ACTORES.items():
        l.append(f'    {id_}(["👤 {nombre}"])')
    l.append('    USR -. generaliza .-> MINA')
    l.append('    USR -. generaliza .-> OFI')
    l.append('    USR -. generaliza .-> ADM')
    l.append('    subgraph SIS["Sistema de pedidos y despachos mina–oficina"]')
    l.append('        direction TB')
    for m, titulo, casos in modulos:
        mid = m.split('-')[0]
        l.append(f'        subgraph {mid}["{titulo}"]')
        for codigo, nombre, _, _ in casos:
            nid = codigo.replace('-', '').replace('.', '_')
            l.append(f'            {nid}(["{codigo} {nombre}"])')
        l.append('        end')
    l.append('    end')
    for m, _, casos in modulos:
        ids = [c[0].replace('-', '').replace('.', '_') for c in casos]
        l.append('    ' + ' ~~~ '.join(ids))
    for m, _, casos in modulos:
        for codigo, _, actor, _ in casos:
            nid = codigo.replace('-', '').replace('.', '_')
            l.append(f'    {ACTORES[actor][0]} --- {nid}')
    l.append('    classDef actor fill:#fff,stroke:#333,stroke-width:2px')
    l.append('    class USR,MINA,OFI,ADM actor')

    tabla = []
    for m, titulo, casos in modulos:
        for codigo, nombre, actor, ruta in casos:
            tabla.append(f'| [{codigo}]({ruta}) | {nombre} | {actor} | {m.split("-")[0]} |')
    total = sum(len(c) for _, _, c in modulos)
    contenido = f'''# Diagrama de casos de uso del sistema

> Generado por `scripts/docs/generar_casos_de_uso.py` desde el título y el actor de cada caso de uso en `docs/modulos/`. Si cambia un caso de uso, se vuelve a generar.

Un solo diagrama para todo el sistema: {total} casos de uso agrupados por módulo dentro del límite del sistema. Los tres perfiles heredan de «Usuario del sistema» (lo que hace el usuario del sistema lo puede hacer cualquier perfil). Cada columna es un módulo.

```mermaid
{chr(10).join(l)}
```

## Casos de uso por actor

| Caso de uso | Nombre | Actor | Módulo |
|---|---|---|---|
{chr(10).join(tabla)}
'''
    return contenido


def main():
    contenido = construir()
    os.makedirs(os.path.dirname(SALIDA), exist_ok=True)
    open(SALIDA, 'w', encoding='utf-8').write(contenido)
    print(f'{os.path.relpath(SALIDA, ROOT)} actualizado')


if __name__ == '__main__':
    main()
