-- =====================================================================
-- Sistema web de gestión de requerimientos mina–oficina (CONSMIN E.I.R.L.)
-- D07 Diseño de base de datos · Pruebas de integridad de la base
-- PostgreSQL 16 · Autor: Adler Omonte Sánchez · v1.0 · 16/12/2026
-- Ejecutar como pedidos_app en la base de pruebas, después de los scripts 00 a 06:
--   psql -v ON_ERROR_STOP=1 -U pedidos_app -d <base_prueba> -f 07_pruebas.sql
-- Todo ocurre dentro de una transacción que termina en ROLLBACK: no deja datos.
-- Cada prueba imprime «OK Pnn …»; si una falla, el script se detiene con el error.
-- =====================================================================
\set QUIET on
SET client_min_messages = notice;
SET search_path = pedidos, public;
BEGIN;

-- Datos mínimos de apoyo
INSERT INTO public.usuario (id, nombre_usuario, correo, nombres, apellidos, clave) OVERRIDING SYSTEM VALUE VALUES
 (9001, 'mina1', 'mina1@prueba.pe', 'Usuario', 'Mina', 'x'), (9002, 'ofi1', 'ofi1@prueba.pe', 'Usuario', 'Oficina', 'x'),
 (9003, 'adm1', 'adm1@prueba.pe', 'Usuario', 'Admin', 'x');
INSERT INTO usuario_perfil (usuario_id, perfil) VALUES (9001, 'UNIDAD_MINERA'), (9002, 'OFICINA'), (9003, 'ADMINISTRADOR');

CREATE TEMP TABLE ctx AS SELECT
  (SELECT id FROM unidad_medida WHERE nombre = 'unidad') AS um,
  (SELECT id FROM tipo_vehiculo WHERE nombre = 'Camioneta') AS tv,
  (SELECT id FROM tipo_equipo WHERE nombre = 'Bomba') AS te;

-- P01–P03 · Códigos correlativos (HT02 CA2, CA3)
DO $$
DECLARE a varchar; b varchar; c varchar; d varchar;
BEGIN
  a := siguiente_correlativo('PED', '2026-12-16 10:00-05');
  b := siguiente_correlativo('PED', '2026-12-16 10:01-05');
  ASSERT a = 'PED-2026-00001' AND b = 'PED-2026-00002', format('P01 falló: %s %s', a, b);
  RAISE NOTICE 'OK P01 correlativos consecutivos sin repetir: %, %', a, b;
  c := siguiente_correlativo('PED', '2027-01-01 04:30+00');   -- 31/12/2026 23:30 en Lima
  d := siguiente_correlativo('PED', '2027-01-01 00:10-05');   -- 01/01/2027 00:10 en Lima
  ASSERT c = 'PED-2026-00003' AND d = 'PED-2027-00001', format('P02 falló: %s %s', c, d);
  RAISE NOTICE 'OK P02 reinicio anual por hora de Lima: % y %', c, d;
  ASSERT siguiente_correlativo('DES', '2026-12-16') = 'DES-2026-00001' AND siguiente_correlativo('MAN', '2026-12-16') = 'MAN-2026-00001', 'P03 falló';
  RAISE NOTICE 'OK P03 series PED, DES y MAN independientes';
END $$;

-- P04–P06 · Auditoría de solo inserción (HT02 CA4, RNF12)
INSERT INTO evento_auditoria (usuario_id, accion, entidad, entidad_id, valores_nuevos) VALUES (9002, 'CREAR', 'pedido', 1, '{"estado":"ENVIADO"}');
DO $$ BEGIN
  BEGIN UPDATE evento_auditoria SET motivo = 'x'; RAISE EXCEPTION 'P04 falló: se permitió UPDATE';
  EXCEPTION WHEN insufficient_privilege THEN RAISE NOTICE 'OK P04 UPDATE sobre la auditoría rechazado'; END;
  BEGIN DELETE FROM evento_auditoria; RAISE EXCEPTION 'P05 falló: se permitió DELETE';
  EXCEPTION WHEN insufficient_privilege THEN RAISE NOTICE 'OK P05 DELETE sobre la auditoría rechazado'; END;
  BEGIN DELETE FROM pedido; RAISE EXCEPTION 'P06 falló: se permitió DELETE';
  EXCEPTION WHEN insufficient_privilege THEN RAISE NOTICE 'OK P06 la aplicación no puede borrar pedidos (baja lógica)'; END;
END $$;

-- P07–P11 · Restricciones del pedido y del ítem (D03 §9.1, §9.2)
DO $$
DECLARE v_um bigint := (SELECT um FROM ctx); v_p bigint;
BEGIN
  INSERT INTO pedido (codigo, uuid_cliente, tipo, fecha_necesaria, fecha_hora_dispositivo, usuario_solicitante_id, usuario_registro_id)
  VALUES ('PED-2026-00001', '11111111-1111-1111-1111-111111111111', 'REGULAR', current_date + 1, now(), 9001, 9001) RETURNING id INTO v_p;
  BEGIN
    INSERT INTO pedido (codigo, uuid_cliente, tipo, fecha_necesaria, fecha_hora_dispositivo, usuario_solicitante_id, usuario_registro_id)
    VALUES ('PED-2026-00099', '11111111-1111-1111-1111-111111111111', 'REGULAR', current_date + 1, now(), 9001, 9001);
    RAISE EXCEPTION 'P07 falló';
  EXCEPTION WHEN unique_violation THEN RAISE NOTICE 'OK P07 un reenvío con el mismo identificador del dispositivo no duplica el pedido (RF08)'; END;
  BEGIN
    INSERT INTO pedido (codigo, uuid_cliente, tipo, fecha_necesaria, fecha_hora_dispositivo, usuario_solicitante_id, usuario_registro_id)
    VALUES ('PED-2026-00098', gen_random_uuid(), 'URGENTE', current_date, now(), 9001, 9001);
    RAISE EXCEPTION 'P08 falló';
  EXCEPTION WHEN check_violation THEN RAISE NOTICE 'OK P08 pedido urgente sin motivo rechazado'; END;
  BEGIN
    INSERT INTO pedido (codigo, uuid_cliente, tipo, fecha_necesaria, fecha_hora_dispositivo, usuario_solicitante_id, usuario_registro_id)
    VALUES ('PED-2026-00097', gen_random_uuid(), 'REGULAR', current_date - 1, now(), 9001, 9001);
    RAISE EXCEPTION 'P09 falló';
  EXCEPTION WHEN check_violation THEN RAISE NOTICE 'OK P09 fecha necesaria anterior a la de creación rechazada'; END;
  BEGIN
    INSERT INTO pedido_item (pedido_id, descripcion, cantidad, unidad_medida_id, usuario_registro_id) VALUES (v_p, 'Clavos', 0, v_um, 9001);
    RAISE EXCEPTION 'P10 falló';
  EXCEPTION WHEN check_violation THEN RAISE NOTICE 'OK P10 cantidad cero rechazada'; END;
  BEGIN
    INSERT INTO pedido_item (pedido_id, descripcion, cantidad, unidad_medida_id, usuario_registro_id, estado) VALUES (v_p, 'Clavos', 1, v_um, 9001, 'NO_ENVIADO');
    RAISE EXCEPTION 'P11 falló';
  EXCEPTION WHEN check_violation THEN RAISE NOTICE 'OK P11 No enviar sin motivo rechazado (RN09)'; END;
END $$;

-- P12 · Catálogo sin duplicados por mayúsculas, tildes ni espacios (HT01 CA4.3, CA5.2)
DO $$ BEGIN
  INSERT INTO item_catalogo (nombre) VALUES ('Pala  tipo cuchara');
  BEGIN INSERT INTO item_catalogo (nombre) VALUES ('PALA TIPO CUCHARA '); RAISE EXCEPTION 'P12 falló';
  EXCEPTION WHEN unique_violation THEN RAISE NOTICE 'OK P12 «PALA TIPO CUCHARA » se reconoce como duplicado'; END;
  BEGIN INSERT INTO categoria_item (nombre) VALUES ('UTILES'); RAISE EXCEPTION 'P12b falló';
  EXCEPTION WHEN unique_violation THEN RAISE NOTICE 'OK P12 «UTILES» se reconoce como «Útiles»'; END;
END $$;

-- P13–P16 · Estado calculado del pedido (D03 §8.3) con el ejemplo del D03:
-- 8 ítems, 5 recibidos, 1 no enviado y 2 postergados → RECIBIDO_CON_PENDIENTES
DO $$
DECLARE v_um bigint := (SELECT um FROM ctx); v_p bigint; v_ch bigint; v_ve bigint; v_d bigint; v_i bigint; k int;
        v_mot bigint := (SELECT id FROM motivo_no_envio WHERE nombre = 'Ya enviado');
BEGIN
  INSERT INTO pedido (codigo, uuid_cliente, tipo, fecha_necesaria, fecha_hora_dispositivo, usuario_solicitante_id, usuario_registro_id)
  VALUES ('PED-2026-00002', gen_random_uuid(), 'SEMANAL_VIVERES', current_date + 2, now(), 9001, 9001) RETURNING id INTO v_p;
  FOR k IN 1..8 LOOP
    INSERT INTO pedido_item (pedido_id, descripcion, cantidad, unidad_medida_id, usuario_registro_id) VALUES (v_p, 'Ítem ' || k, k, v_um, 9001);
  END LOOP;
  ASSERT calcular_estado_pedido(v_p) = 'ENVIADO', 'P13a';
  INSERT INTO pedido_lectura (pedido_id, usuario_id) VALUES (v_p, 9002);
  ASSERT calcular_estado_pedido(v_p) = 'LEIDO', 'P13b';
  UPDATE pedido_item SET estado = 'POR_COMPRAR' WHERE pedido_id = v_p AND descripcion = 'Ítem 1';
  ASSERT calcular_estado_pedido(v_p) = 'EN_ATENCION', 'P13c';
  RAISE NOTICE 'OK P13 ENVIADO → LEIDO → EN_ATENCION';

  INSERT INTO chofer (nombres, apellidos, dni) VALUES ('Juan', 'Pérez', '40000001') RETURNING id INTO v_ch;
  INSERT INTO vehiculo (placa, tipo_vehiculo_id, titularidad, chofer_habitual_id) VALUES ('ABC-123', (SELECT tv FROM ctx), 'PROPIO', v_ch) RETURNING id INTO v_ve;
  INSERT INTO despacho (codigo, sentido, vehiculo_id, chofer_id, fecha_hora_salida, usuario_registro_id)
  VALUES ('DES-2026-00001', 'HACIA_MINA', v_ve, v_ch, now(), 9002) RETURNING id INTO v_d;
  UPDATE pedido_item SET estado = 'DESPACHADO' WHERE pedido_id = v_p AND descripcion IN ('Ítem 1','Ítem 2','Ítem 3','Ítem 4','Ítem 5');
  INSERT INTO despacho_detalle (despacho_id, pedido_item_id, cantidad_enviada)
  SELECT v_d, id, cantidad FROM pedido_item WHERE pedido_id = v_p AND estado = 'DESPACHADO';
  ASSERT calcular_estado_pedido(v_p) = 'DESPACHO_PARCIAL', 'P14a';
  UPDATE pedido_item SET estado = 'NO_ENVIADO', motivo_no_envio_id = v_mot WHERE pedido_id = v_p AND descripcion = 'Ítem 6';
  UPDATE pedido_item SET estado = 'POSTERGADO', motivo_postergacion = 'Sin stock', fecha_prevista = current_date + 3
   WHERE pedido_id = v_p AND descripcion IN ('Ítem 7', 'Ítem 8');
  RAISE NOTICE 'OK P14 DESPACHO_PARCIAL';
  UPDATE despacho_detalle SET cantidad_recibida = cantidad_enviada, estado_recepcion = 'CONFORME', fecha_recepcion = now(), usuario_recepcion_id = 9001
   WHERE despacho_id = v_d;
  UPDATE pedido_item SET estado = 'RECIBIDO' WHERE pedido_id = v_p AND estado = 'DESPACHADO';
  ASSERT calcular_estado_pedido(v_p) = 'RECIBIDO_CON_PENDIENTES', 'P15 falló: ' || calcular_estado_pedido(v_p);
  RAISE NOTICE 'OK P15 ejemplo del D03 (5 recibidos, 1 no enviado, 2 postergados): RECIBIDO_CON_PENDIENTES';
  UPDATE pedido_item SET estado = 'ANULADO', motivo_anulacion = 'Ya no se requiere', fecha_anulacion = now(), usuario_anulacion_id = 9001,
         motivo_postergacion = NULL, fecha_prevista = NULL
   WHERE pedido_id = v_p AND estado = 'POSTERGADO';
  ASSERT calcular_estado_pedido(v_p) = 'CERRADO', 'P16 falló: ' || calcular_estado_pedido(v_p);
  RAISE NOTICE 'OK P16 al anular los postergados, el pedido queda CERRADO';
END $$;

-- P17–P19 · Despacho y recepción (RN24, D03 §9.6)
DO $$
DECLARE v_d bigint := (SELECT id FROM despacho WHERE codigo = 'DES-2026-00001');
        v_i bigint := (SELECT id FROM pedido_item WHERE descripcion = 'Ítem 3' LIMIT 1);
BEGIN
  BEGIN UPDATE despacho_detalle SET cantidad_recibida = cantidad_enviada + 1 WHERE despacho_id = v_d; RAISE EXCEPTION 'P17 falló';
  EXCEPTION WHEN check_violation THEN RAISE NOTICE 'OK P17 cantidad recibida mayor que la enviada rechazada'; END;
  BEGIN INSERT INTO despacho_detalle (despacho_id) VALUES (v_d); RAISE EXCEPTION 'P18 falló';
  EXCEPTION WHEN check_violation THEN RAISE NOTICE 'OK P18 una fila de carga debe llevar un ítem o un equipo, no ninguno ni ambos'; END;
  BEGIN UPDATE despacho_detalle SET estado_recepcion = 'DANADO', comentario_recepcion = NULL WHERE pedido_item_id = v_i; RAISE EXCEPTION 'P19 falló';
  EXCEPTION WHEN check_violation THEN RAISE NOTICE 'OK P19 recepción dañada sin comentario rechazada'; END;
END $$;

-- P20–P22 · Mantenimiento (RN26, RF37)
DO $$
DECLARE v_e bigint; v_o bigint;
BEGIN
  INSERT INTO equipo (tipo_equipo_id, marca, usuario_creacion_id) VALUES ((SELECT te FROM ctx), 'Honda', 9001) RETURNING id INTO v_e;
  INSERT INTO orden_mantenimiento (codigo, equipo_id, falla_observada, fecha_falla, detiene_operacion, usuario_reporta_id)
  VALUES ('MAN-2026-00001', v_e, 'No bombea', current_date, true, 9001) RETURNING id INTO v_o;
  BEGIN
    INSERT INTO orden_mantenimiento (codigo, equipo_id, falla_observada, fecha_falla, detiene_operacion, usuario_reporta_id)
    VALUES ('MAN-2026-00002', v_e, 'Otra falla', current_date, false, 9001);
    RAISE EXCEPTION 'P20 falló';
  EXCEPTION WHEN unique_violation THEN RAISE NOTICE 'OK P20 un equipo no puede tener dos órdenes abiertas (RN26)'; END;
  BEGIN UPDATE orden_mantenimiento SET estado = 'EN_TALLER' WHERE id = v_o; RAISE EXCEPTION 'P21 falló';
  EXCEPTION WHEN check_violation THEN RAISE NOTICE 'OK P21 EN_TALLER exige taller (RF37)'; END;
  UPDATE orden_mantenimiento SET estado = 'EN_OPERACION', fecha_cierre = now() WHERE id = v_o;
  INSERT INTO orden_mantenimiento (codigo, equipo_id, falla_observada, fecha_falla, detiene_operacion, usuario_reporta_id)
  VALUES ('MAN-2026-00003', v_e, 'Nueva falla tras la reparación', current_date, false, 9001);
  RAISE NOTICE 'OK P22 cerrada la orden, una nueva falla del mismo equipo genera otra orden (RN26)';
  ASSERT (SELECT ubicacion FROM v_equipo_ubicacion WHERE equipo_id = v_e) = 'UNIDAD MINERA', 'P22b';
END $$;

-- P23 · Historial de solo inserción
DO $$ BEGIN
  INSERT INTO historial_estado_item (pedido_item_id, estado_nuevo, evento, usuario_id)
  SELECT id, 'REGISTRADO', 'REGISTRAR', 9001 FROM pedido_item LIMIT 1;
  BEGIN UPDATE historial_estado_item SET comentario = 'cambio'; RAISE EXCEPTION 'P23 falló';
  EXCEPTION WHEN insufficient_privilege THEN RAISE NOTICE 'OK P23 el historial del ítem no admite cambios'; END;
END $$;

\echo 'Todas las pruebas terminaron. Se deshacen los datos de prueba.'
ROLLBACK;
