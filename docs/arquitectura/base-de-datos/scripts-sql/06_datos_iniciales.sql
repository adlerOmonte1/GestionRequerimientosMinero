-- =====================================================================
-- Sistema web de gestión de requerimientos mina–oficina (CONSMIN E.I.R.L.)
-- D07 Diseño de base de datos · Datos iniciales de catálogos y parámetros
-- PostgreSQL 16 · esquema «pedidos» · Autor: Adler Omonte Sánchez · v1.0 · 16/12/2026
-- Generado a partir de la definición única del esquema (fuentes/esquema.py).
-- Ejecutar como pedidos_propietario (o pedidos_app) después de crear las tablas.
-- =====================================================================

SET search_path = pedidos, public;
-- Valores iniciales de D03 §9.8 (HT01 CA4.1). El Administrador puede ampliarlos y desactivarlos.

-- Perfiles del sistema (RF02). El primer Administrador se crea con el comando de Django
-- «crear_administrador», porque su contraseña debe cifrarse con el algoritmo de Django.
INSERT INTO pedidos.rol (nombre) VALUES ('UNIDAD_MINERA'), ('OFICINA'), ('ADMINISTRADOR');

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

-- Clase de cada tipo: PROPUESTA pendiente de confirmar por el usuario (D03 §9.5 dice «menor o mayor, según el tipo»
-- sin fijar la tabla de correspondencia).
INSERT INTO pedidos.tipo_vehiculo (nombre, clase) VALUES
    ('Camioneta', 'MENOR'),
    ('Volquete', 'MAYOR'),
    ('Camión', 'MAYOR'),
    ('Otro', 'MENOR');

-- Frentes o áreas: ejemplos que da el D03 §9.1; PROPUESTA pendiente de confirmar con la unidad minera.
INSERT INTO pedidos.frente_area (nombre) VALUES
    ('Campamento'),
    ('Cocina'),
    ('Frente de trabajo'),
    ('Maquinaria');

-- Parámetros (RF50). Los plazos de alerta y la inactividad de sesión son PROPUESTAS del D06 pendientes de confirmar.
INSERT INTO pedidos.parametro_sistema (clave, valor, tipo_dato, descripcion) VALUES
    ('plazo_alerta_urgente_min', '30', 'ENTERO', 'Minutos sin lectura o sin decisión tras los que se alerta un pedido urgente (RF43). Propuesta.'),
    ('plazo_alerta_regular_min', '180', 'ENTERO', 'Minutos sin lectura o sin decisión tras los que se alerta un pedido regular o semanal (RF43). Propuesta.'),
    ('sesion_inactividad_min', '480', 'ENTERO', 'Minutos de inactividad tras los que vence la sesión (RNF22). Propuesta.'),
    ('intentos_fallidos_bloqueo', '5', 'ENTERO', 'Intentos fallidos consecutivos que bloquean la cuenta (RNF22, HT01 CA1.3).'),
    ('foto_tamano_max_kb', '1024', 'ENTERO', 'Tamaño máximo de una fotografía comprimida (RNF05).');
