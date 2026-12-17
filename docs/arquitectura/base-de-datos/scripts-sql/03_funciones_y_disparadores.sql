-- =====================================================================
-- Sistema web de gestión de requerimientos mina–oficina (CONSMIN E.I.R.L.)
-- D07 Diseño de base de datos · Funciones, disparadores y vistas
-- PostgreSQL 16 · esquema «pedidos» · Autor: Adler Omonte Sánchez · v1.0 · 16/12/2026
-- Generado a partir de la definición única del esquema (fuentes/esquema.py).
-- Ejecutar como pedidos_propietario, después del script 02.
-- =====================================================================

SET search_path = pedidos, public;

-- ---------------------------------------------------------------------
-- normalizar: minúsculas, sin tildes y con espacios simples (HU01 CA4.3, CA5.2; RF07)
-- ---------------------------------------------------------------------
CREATE OR REPLACE FUNCTION pedidos.normalizar(p_texto text)
RETURNS text LANGUAGE sql IMMUTABLE PARALLEL SAFE STRICT AS $$
    SELECT lower(regexp_replace(btrim(public.unaccent('public.unaccent'::regdictionary, p_texto)), '\s+', ' ', 'g'))
$$;
COMMENT ON FUNCTION pedidos.normalizar(text) IS 'Texto en minúsculas, sin tildes y con espacios simples, para unicidad y búsqueda.';

-- ---------------------------------------------------------------------
-- siguiente_correlativo: PED/DES/MAN-AAAA-NNNNN con reinicio anual (HT02 CA2, CA3; ADR-07)
-- Se llama dentro de la transacción que crea el registro: SELECT ... FOR UPDATE bloquea la fila
-- del contador hasta el COMMIT, por lo que dos usuarios simultáneos nunca obtienen el mismo número
-- y un ROLLBACK no deja huecos.
-- ---------------------------------------------------------------------
CREATE OR REPLACE FUNCTION pedidos.siguiente_correlativo(p_prefijo varchar, p_momento timestamptz DEFAULT now())
RETURNS varchar LANGUAGE plpgsql AS $$
DECLARE
    v_anio  smallint := extract(year FROM p_momento AT TIME ZONE 'America/Lima');
    v_valor integer;
BEGIN
    INSERT INTO pedidos.contador_correlativo (prefijo, anio, ultimo_valor)
    VALUES (p_prefijo, v_anio, 0)
    ON CONFLICT (prefijo, anio) DO NOTHING;

    SELECT ultimo_valor + 1 INTO v_valor
      FROM pedidos.contador_correlativo
     WHERE prefijo = p_prefijo AND anio = v_anio
       FOR UPDATE;

    IF v_valor > 99999 THEN
        RAISE EXCEPTION 'Se agotó la serie % del año %', p_prefijo, v_anio;
    END IF;

    UPDATE pedidos.contador_correlativo SET ultimo_valor = v_valor
     WHERE prefijo = p_prefijo AND anio = v_anio;

    RETURN format('%s-%s-%s', p_prefijo, v_anio, lpad(v_valor::text, 5, '0'));
END $$;

-- ---------------------------------------------------------------------
-- Tablas de solo inserción: auditoría e historiales (RF44, RNF12, HT02 CA4)
-- Doble protección: el rol pedidos_app no tiene UPDATE/DELETE (script 05) y este disparador
-- rechaza el cambio aunque lo intente el dueño del esquema.
-- ---------------------------------------------------------------------
CREATE OR REPLACE FUNCTION pedidos.rechazar_cambio()
RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN
    RAISE EXCEPTION 'La tabla %.% es de solo inserción: no admite %', TG_TABLE_SCHEMA, TG_TABLE_NAME, TG_OP
        USING ERRCODE = 'insufficient_privilege';
END $$;

CREATE TRIGGER tg_historial_estado_pedido_solo_insercion BEFORE UPDATE OR DELETE ON pedidos.historial_estado_pedido
    FOR EACH ROW EXECUTE FUNCTION pedidos.rechazar_cambio();
CREATE TRIGGER tg_historial_estado_pedido_sin_truncate BEFORE TRUNCATE ON pedidos.historial_estado_pedido
    FOR EACH STATEMENT EXECUTE FUNCTION pedidos.rechazar_cambio();
CREATE TRIGGER tg_historial_estado_item_solo_insercion BEFORE UPDATE OR DELETE ON pedidos.historial_estado_item
    FOR EACH ROW EXECUTE FUNCTION pedidos.rechazar_cambio();
CREATE TRIGGER tg_historial_estado_item_sin_truncate BEFORE TRUNCATE ON pedidos.historial_estado_item
    FOR EACH STATEMENT EXECUTE FUNCTION pedidos.rechazar_cambio();
CREATE TRIGGER tg_historial_estado_orden_solo_insercion BEFORE UPDATE OR DELETE ON pedidos.historial_estado_orden
    FOR EACH ROW EXECUTE FUNCTION pedidos.rechazar_cambio();
CREATE TRIGGER tg_historial_estado_orden_sin_truncate BEFORE TRUNCATE ON pedidos.historial_estado_orden
    FOR EACH STATEMENT EXECUTE FUNCTION pedidos.rechazar_cambio();
CREATE TRIGGER tg_evento_auditoria_solo_insercion BEFORE UPDATE OR DELETE ON pedidos.evento_auditoria
    FOR EACH ROW EXECUTE FUNCTION pedidos.rechazar_cambio();
CREATE TRIGGER tg_evento_auditoria_sin_truncate BEFORE TRUNCATE ON pedidos.evento_auditoria
    FOR EACH STATEMENT EXECUTE FUNCTION pedidos.rechazar_cambio();

-- ---------------------------------------------------------------------
-- calcular_estado_pedido: reglas del D03 §8.3 (RF23, RN02)
-- La capa de dominio de la API aplica la misma regla; esta función sirve para verificarla
-- y para recalcular datos en mantenimiento.
-- ---------------------------------------------------------------------
CREATE OR REPLACE FUNCTION pedidos.calcular_estado_pedido(p_pedido_id bigint)
RETURNS varchar LANGUAGE sql STABLE AS $$
WITH p AS (SELECT * FROM pedidos.pedido WHERE id = p_pedido_id),
     i AS (SELECT estado FROM pedidos.pedido_item WHERE pedido_id = p_pedido_id),
     v AS (SELECT estado FROM i WHERE estado <> 'ANULADO'),
     r AS (SELECT EXISTS (
              SELECT 1 FROM pedidos.despacho_detalle dd
                JOIN pedidos.pedido_item pi ON pi.id = dd.pedido_item_id
                JOIN pedidos.despacho d ON d.id = dd.despacho_id
               WHERE pi.pedido_id = p_pedido_id AND dd.fecha_recepcion IS NOT NULL AND d.estado <> 'ANULADO') AS hay)
SELECT CASE
    WHEN (SELECT fecha_anulacion IS NOT NULL FROM p)
      OR ((SELECT count(*) FROM i) > 0 AND NOT EXISTS (SELECT 1 FROM v))                         THEN 'ANULADO'
    WHEN EXISTS (SELECT 1 FROM v)
     AND NOT EXISTS (SELECT 1 FROM v WHERE estado NOT IN ('RECIBIDO', 'RECIBIDO_CON_OBSERVACION', 'NO_ENVIADO')) THEN 'CERRADO'
    WHEN (SELECT hay FROM r)                                                                      THEN 'RECIBIDO_CON_PENDIENTES'
    WHEN EXISTS (SELECT 1 FROM v WHERE estado = 'DESPACHADO')
     AND NOT EXISTS (SELECT 1 FROM v WHERE estado NOT IN ('DESPACHADO', 'RECIBIDO', 'RECIBIDO_CON_OBSERVACION', 'NO_ENVIADO')) THEN 'DESPACHADO'
    WHEN EXISTS (SELECT 1 FROM v WHERE estado = 'DESPACHADO')                                     THEN 'DESPACHO_PARCIAL'
    WHEN EXISTS (SELECT 1 FROM v WHERE estado <> 'REGISTRADO')                                    THEN 'EN_ATENCION'
    WHEN EXISTS (SELECT 1 FROM pedidos.pedido_lectura WHERE pedido_id = p_pedido_id)              THEN 'LEIDO'
    ELSE 'ENVIADO'
END
$$;

-- ---------------------------------------------------------------------
-- Vistas de consulta (atributos derivados, sin duplicar datos: 3FN)
-- ---------------------------------------------------------------------
-- Ubicación y estado actuales de cada equipo (RF40).
CREATE OR REPLACE VIEW pedidos.v_equipo_ubicacion AS
SELECT e.id AS equipo_id, te.nombre AS tipo_equipo, e.marca, e.modelo, e.codigo_interno, e.numero_serie,
       o.id AS orden_id, o.codigo AS orden_codigo, o.estado AS estado_orden,
       CASE
         WHEN e.fecha_baja IS NOT NULL                                  THEN 'DADO DE BAJA'
         WHEN o.id IS NULL OR o.estado IN ('REPORTADO', 'EN_OPERACION') THEN 'UNIDAD MINERA'
         WHEN o.estado IN ('EN_TRASLADO_A_OFICINA', 'EN_TRASLADO_A_MINA') THEN 'EN TRÁNSITO'
         WHEN o.estado IN ('EN_OFICINA', 'EN_ALMACEN')                  THEN 'OFICINA ADMINISTRATIVA'
         WHEN o.estado = 'EN_TALLER'                                    THEN 'TALLER: ' || t.nombre
       END AS ubicacion
  FROM pedidos.equipo e
  JOIN pedidos.tipo_equipo te ON te.id = e.tipo_equipo_id
  LEFT JOIN LATERAL (SELECT * FROM pedidos.orden_mantenimiento om
                      WHERE om.equipo_id = e.id ORDER BY om.fecha_reporte DESC, om.id DESC LIMIT 1) o ON true
  LEFT JOIN pedidos.taller_externo t ON t.id = o.taller_externo_id;

-- Tiempo de cada etapa de una orden, a partir de su historial (RF39).
CREATE OR REPLACE VIEW pedidos.v_tiempo_etapa_orden AS
SELECT h.orden_mantenimiento_id, h.estado_nuevo AS etapa, h.fecha_hora AS inicio,
       lead(h.fecha_hora) OVER w AS fin,
       coalesce(lead(h.fecha_hora) OVER w, now()) - h.fecha_hora AS duracion,
       lead(h.fecha_hora) OVER w IS NULL AS en_curso
  FROM pedidos.historial_estado_orden h
WINDOW w AS (PARTITION BY h.orden_mantenimiento_id ORDER BY h.fecha_hora, h.id);

-- Resumen de ítems por estado de cada pedido (RF23).
CREATE OR REPLACE VIEW pedidos.v_pedido_resumen AS
SELECT p.id AS pedido_id, p.codigo, p.estado, p.tipo, p.fecha_registro, p.fecha_necesaria,
       count(i.id) FILTER (WHERE i.estado <> 'ANULADO') AS items_vigentes,
       jsonb_object_agg(coalesce(i.estado, 'SIN_ITEMS'), 1) - 'SIN_ITEMS' AS estados_presentes,
       count(i.id) FILTER (WHERE i.estado IN ('RECIBIDO', 'RECIBIDO_CON_OBSERVACION')) AS items_recibidos,
       count(i.id) FILTER (WHERE i.estado = 'FALTANTE') AS items_faltantes
  FROM pedidos.pedido p
  LEFT JOIN pedidos.pedido_item i ON i.pedido_id = p.id
 GROUP BY p.id;

-- Clase del vehículo según su tipo (D03 §9.5).
CREATE OR REPLACE VIEW pedidos.v_vehiculo AS
SELECT v.id, v.placa, tv.nombre AS tipo, tv.clase, v.titularidad, v.propietario,
       c.nombres || ' ' || c.apellidos AS conductor_habitual, v.activo
  FROM pedidos.vehiculo v
  JOIN pedidos.tipo_vehiculo tv ON tv.id = v.tipo_vehiculo_id
  JOIN pedidos.chofer c ON c.id = v.chofer_habitual_id;
