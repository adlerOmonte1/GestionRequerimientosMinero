"""Valores iniciales de los catálogos y los parámetros (D03 §9.8, CU-01.4 CA4.1).

Copia literal del script 06_datos_iniciales.sql del D07: los valores no se escriben a mano en Python.
El Administrador puede ampliarlos y desactivarlos después.
"""

from django.db import migrations

VALORES_INICIALES = """
INSERT INTO pedidos.unidad_medida (nombre, grupo, orden) VALUES
    ('unidad', 'CONTEO', 1),
    ('par', 'CONTEO', 2),
    ('juego', 'CONTEO', 3),
    ('kit', 'CONTEO', 4),
    ('docena', 'CONTEO', 5),
    ('decena', 'CONTEO', 6),
    ('centena', 'CONTEO', 7),
    ('ciento', 'CONTEO', 8),
    ('millar', 'CONTEO', 9),
    ('caja', 'EMPAQUE', 10),
    ('paquete', 'EMPAQUE', 11),
    ('bolsa', 'EMPAQUE', 12),
    ('saco', 'EMPAQUE', 13),
    ('atado', 'EMPAQUE', 14),
    ('frasco', 'EMPAQUE', 15),
    ('lata', 'EMPAQUE', 16),
    ('botella', 'EMPAQUE', 17),
    ('bidón', 'EMPAQUE', 18),
    ('balde', 'EMPAQUE', 19),
    ('cilindro', 'EMPAQUE', 20),
    ('gramo', 'PESO', 21),
    ('kilogramo', 'PESO', 22),
    ('arroba', 'PESO', 23),
    ('quintal', 'PESO', 24),
    ('tonelada', 'PESO', 25),
    ('mililitro', 'VOLUMEN', 26),
    ('litro', 'VOLUMEN', 27),
    ('galón', 'VOLUMEN', 28),
    ('metro', 'LONGITUD_SUPERFICIE', 29),
    ('rollo', 'LONGITUD_SUPERFICIE', 30),
    ('plancha', 'LONGITUD_SUPERFICIE', 31),
    ('pliego', 'LONGITUD_SUPERFICIE', 32),
    ('metro cuadrado', 'LONGITUD_SUPERFICIE', 33);

INSERT INTO pedidos.categoria_item (nombre) VALUES
    ('Víveres e insumos de cocina'),
    ('Herramientas'),
    ('Repuestos'),
    ('Equipos de protección personal'),
    ('Combustibles y lubricantes'),
    ('Materiales de construcción y operación'),
    ('Limpieza y aseo'),
    ('Útiles'),
    ('Botiquín'),
    ('Otros');

INSERT INTO pedidos.motivo_no_envio (nombre, orden) VALUES
    ('Mal pedido', 1),
    ('No necesario', 2),
    ('No viable por decisión estratégica', 3),
    ('Sin existencia en el mercado', 4),
    ('Ya enviado', 5),
    ('Pedido duplicado', 6),
    ('Ya existe en la unidad minera', 7),
    ('Otro', 8);

INSERT INTO pedidos.tipo_equipo (nombre) VALUES
    ('Bomba'),
    ('Compresora'),
    ('Motor'),
    ('Máquina eléctrica'),
    ('Generador'),
    ('Otro');

-- Clase de cada tipo (D03 §9.5; tabla de correspondencia decidida el 17/12/2026, D07 §15 punto 3).
INSERT INTO pedidos.tipo_vehiculo (nombre, clase) VALUES
    ('Camioneta', 'MENOR'),
    ('Volquete', 'MAYOR'),
    ('Camión', 'MAYOR'),
    ('Otro', 'MENOR');

-- Frentes o áreas iniciales (D03 §9.1; decididos el 17/12/2026, D07 §15 punto 4). Se completan al cargar los datos reales.
INSERT INTO pedidos.frente_area (nombre) VALUES
    ('Campamento'),
    ('Cocina'),
    ('Frente de trabajo'),
    ('Maquinaria');

-- Parámetros (RF50), decididos el 17/12/2026. El Administrador los cambia desde W31.
INSERT INTO pedidos.parametro_sistema (clave, valor, tipo_dato, descripcion) VALUES
    ('plazo_alerta_urgente_min', '30', 'ENTERO', 'Minutos sin lectura o sin decisión tras los que se alerta un pedido urgente (RF43).'),
    ('plazo_alerta_regular_min', '180', 'ENTERO', 'Minutos sin lectura o sin decisión tras los que se alerta un pedido regular o semanal (RF43).'),
    ('sesion_inactividad_min', '480', 'ENTERO', 'Minutos de inactividad tras los que vence la sesión (RNF22).'),
    ('intentos_fallidos_bloqueo', '5', 'ENTERO', 'Intentos fallidos consecutivos que bloquean la cuenta (RNF22, HU01 CA1.3).'),
    ('bloqueo_duracion_min', '30', 'ENTERO', 'Minutos que dura el bloqueo temporal tras los intentos fallidos; el Administrador también puede desbloquear (RNF22, D06 §13).'),
    ('foto_tamano_max_kb', '1024', 'ENTERO', 'Tamaño máximo de una fotografía comprimida (RNF05).');
"""

# Al revertir se vacían las tablas.
BORRAR_VALORES = """
DELETE FROM pedidos.parametro_sistema;
DELETE FROM pedidos.frente_area;
DELETE FROM pedidos.tipo_vehiculo;
DELETE FROM pedidos.tipo_equipo;
DELETE FROM pedidos.motivo_no_envio;
DELETE FROM pedidos.categoria_item;
DELETE FROM pedidos.unidad_medida;
"""


class Migration(migrations.Migration):
    dependencies = [("catalogos", "0001_tablas_del_catalogo")]

    operations = [migrations.RunSQL(VALORES_INICIALES, reverse_sql=BORRAR_VALORES)]
