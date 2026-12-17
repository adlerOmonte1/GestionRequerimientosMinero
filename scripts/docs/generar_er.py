"""Genera docs/diagramas/entidad-relacion.md desde los scripts SQL del D07.

El diagrama no se edita a mano: se cambia el SQL (o, cuando exista, las migraciones)
y se vuelve a correr este script.

Uso: python3 scripts/docs/generar_er.py
"""
import os
import re

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
SQL = os.path.join(ROOT, 'docs', 'arquitectura', 'base-de-datos', 'scripts-sql')
SALIDA = os.path.join(ROOT, 'docs', 'diagramas', 'entidad-relacion.md')
ARCHIVOS = ['02_tablas.sql']

GRUPOS = [
    ('Usuarios y perfiles', ['rol', 'usuario', 'suscripcion_push']),
    ('Catálogos', ['unidad_medida', 'categoria_item', 'item_catalogo', 'motivo_no_envio', 'frente_area',
                   'tipo_equipo', 'tipo_vehiculo', 'taller_externo', 'parametro_sistema', 'chofer', 'vehiculo']),
    ('Pedidos y atención', ['pedido', 'pedido_lectura', 'historial_estado_pedido', 'pedido_item', 'consulta_item',
                           'asignacion_item', 'historial_estado_item']),
    ('Despachos y recepción', ['despacho', 'despacho_detalle']),
    ('Mantenimiento', ['equipo', 'orden_mantenimiento', 'historial_estado_orden']),
    ('Transversales', ['evento_auditoria', 'notificacion', 'contador_correlativo']),
]


def leer():
    texto = ''
    for a in ARCHIVOS:
        texto += open(os.path.join(SQL, a), encoding='utf-8').read() + '\n'
    texto = re.sub(r'--[^\n]*', '', texto)
    tablas, nulos, unicos = {}, {}, {}
    for m in re.finditer(r'CREATE TABLE\s+(?:\w+\.)?(\w+)\s*\((.*?)\n\);', texto, re.S):
        nombre, cuerpo = m.group(1), m.group(2)
        cols = []
        for linea in cuerpo.split('\n'):
            l = linea.strip().rstrip(',')
            if not l:
                continue
            primera = l.split()[0].upper()
            if primera == 'CONSTRAINT' or primera in ('PRIMARY', 'UNIQUE', 'CHECK', 'FOREIGN', 'EXCLUDE'):
                u = re.search(r'UNIQUE\s*\(([\w\s,]+)\)', l)
                if u and ',' not in u.group(1):
                    unicos.setdefault(nombre, set()).add(u.group(1).strip())
                continue
            p = l.split()
            if len(p) < 2 or not re.match(r'^[a-z_][a-z0-9_]*$', p[0]):
                continue
            tipo = p[1].split('(')[0].lower()
            cols.append((p[0], tipo, 'PRIMARY KEY' in l.upper()))
            nulos[(nombre, p[0])] = 'NOT NULL' not in l.upper() and 'PRIMARY KEY' not in l.upper()
            if re.search(r'\bUNIQUE\b', l.upper()):
                unicos.setdefault(nombre, set()).add(p[0])
        tablas[nombre] = cols
    fks = []
    for m in re.finditer(r'ALTER TABLE\s+(?:\w+\.)?(\w+)\s+ADD CONSTRAINT\s+\w+\s+FOREIGN KEY\s*\((\w+)\)\s*'
                         r'REFERENCES\s+(?:\w+\.)?(\w+)', texto):
        fks.append(m.groups())
    for m in re.finditer(r'CREATE TABLE\s+(?:\w+\.)?(\w+)\s*\((.*?)\n\);', texto, re.S):
        for r in re.finditer(r'^\s*(\w+)[^\n]*REFERENCES\s+(?:\w+\.)?(\w+)', m.group(2), re.M):
            fks.append((m.group(1), r.group(1), r.group(2)))
    return tablas, fks, nulos, unicos


def construir():
    tablas, fks, nulos, unicos = leer()
    fk_cols = {(t, c) for t, c, _ in fks}
    lineas = ['erDiagram']
    for t, cols in tablas.items():
        lineas.append(f'    {t} {{')
        for c, tipo, pk in cols:
            marcas = []
            if pk:
                marcas.append('PK')
            if (t, c) in fk_cols:
                marcas.append('FK')
            if c in unicos.get(t, set()) and not pk:
                marcas.append('UK')
            lineas.append(f'        {tipo} {c} {", ".join(marcas)}'.rstrip())
        lineas.append('    }')
    for t, c, ref in fks:
        izquierda = '|o' if nulos.get((t, c), False) else '||'
        derecha = '|o' if c in unicos.get(t, set()) else 'o{'
        lineas.append(f'    {ref} {izquierda}--{derecha} {t} : "{c}"')

    agrupado = '\n'.join(f'| {g} | {", ".join(f"`{x}`" for x in ts if x in tablas)} |' for g, ts in GRUPOS)
    sin_grupo = [t for t in tablas if not any(t in ts for _, ts in GRUPOS)]
    if sin_grupo:
        agrupado += f'\n| Sin grupo | {", ".join(sin_grupo)} |'

    contenido = f'''# Diagrama entidad-relación del sistema

> Generado por `scripts/docs/generar_er.py` desde `docs/arquitectura/base-de-datos/scripts-sql/` ({", ".join(ARCHIVOS)}). No se edita a mano: se cambia el SQL o las migraciones y se vuelve a generar.

Es el único diagrama de clases de datos del sistema: {len(tablas)} tablas y {len(fks)} llaves foráneas. Todas las tablas son propias del sistema y están en el esquema `pedidos`; `usuario` y `rol` usan los mismos campos que el sistema de ingresos de mineral para una integración futura (RNF17, ADR-18). Las clases del código (modelos de Django) deben coincidir con este diagrama; las demás clases (servicios, vistas) pueden cambiar sin tocarlo.

Notación: `||` uno obligatorio, `|o` cero o uno, `o{{` cero o muchos. La etiqueta de cada relación es la columna FK.

| Grupo | Tablas |
|---|---|
{agrupado}

```mermaid
{chr(10).join(lineas)}
```

Fuente del detalle de cada columna: [D07 Diseño de la base de datos](../expediente/D07-diseno-base-datos.md).
'''
    return contenido


def main():
    contenido = construir()
    os.makedirs(os.path.dirname(SALIDA), exist_ok=True)
    open(SALIDA, 'w', encoding='utf-8').write(contenido)
    print(f'{os.path.relpath(SALIDA, ROOT)} actualizado')


if __name__ == '__main__':
    main()
