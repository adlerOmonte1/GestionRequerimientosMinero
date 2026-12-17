-- =====================================================================
-- Sistema web de gestión de requerimientos mina–oficina (CONSMIN E.I.R.L.)
-- D07 Diseño de base de datos · Índices
-- PostgreSQL 16 · esquema «pedidos» · Autor: Adler Omonte Sánchez · v1.0 · 16/12/2026
-- Generado a partir de la definición única del esquema (fuentes/esquema.py).
-- Ejecutar como pedidos_propietario, después del script 03 (usa pedidos.normalizar).
-- =====================================================================

SET search_path = pedidos, public;

-- Índices de claves foráneas (PostgreSQL no los crea solo).
CREATE INDEX ix_usuario_rol ON pedidos.usuario (rol_id);
CREATE INDEX ix_suscripcion_push_usuario ON pedidos.suscripcion_push (usuario_id);
CREATE INDEX ix_item_catalogo_unidad_medida ON pedidos.item_catalogo (unidad_medida_id);
CREATE INDEX ix_item_catalogo_categoria_item ON pedidos.item_catalogo (categoria_item_id);
CREATE INDEX ix_item_catalogo_usuario_creacion ON pedidos.item_catalogo (usuario_creacion_id);
CREATE INDEX ix_parametro_sistema_usuario_actualizacion ON pedidos.parametro_sistema (usuario_actualizacion_id);
CREATE INDEX ix_vehiculo_tipo_vehiculo ON pedidos.vehiculo (tipo_vehiculo_id);
CREATE INDEX ix_vehiculo_chofer_habitual ON pedidos.vehiculo (chofer_habitual_id);
CREATE INDEX ix_pedido_frente_area ON pedidos.pedido (frente_area_id);
CREATE INDEX ix_pedido_usuario_solicitante ON pedidos.pedido (usuario_solicitante_id);
CREATE INDEX ix_pedido_usuario_registro ON pedidos.pedido (usuario_registro_id);
CREATE INDEX ix_pedido_usuario_anulacion ON pedidos.pedido (usuario_anulacion_id);
CREATE INDEX ix_pedido_lectura_usuario ON pedidos.pedido_lectura (usuario_id);
CREATE INDEX ix_historial_estado_pedido_pedido ON pedidos.historial_estado_pedido (pedido_id);
CREATE INDEX ix_historial_estado_pedido_usuario ON pedidos.historial_estado_pedido (usuario_id);
CREATE INDEX ix_pedido_item_pedido ON pedidos.pedido_item (pedido_id);
CREATE INDEX ix_pedido_item_item_origen ON pedidos.pedido_item (item_origen_id);
CREATE INDEX ix_pedido_item_unidad_medida ON pedidos.pedido_item (unidad_medida_id);
CREATE INDEX ix_pedido_item_categoria_item ON pedidos.pedido_item (categoria_item_id);
CREATE INDEX ix_pedido_item_item_catalogo ON pedidos.pedido_item (item_catalogo_id);
CREATE INDEX ix_pedido_item_motivo_no_envio ON pedidos.pedido_item (motivo_no_envio_id);
CREATE INDEX ix_pedido_item_usuario_anulacion ON pedidos.pedido_item (usuario_anulacion_id);
CREATE INDEX ix_pedido_item_usuario_registro ON pedidos.pedido_item (usuario_registro_id);
CREATE INDEX ix_consulta_item_pedido_item ON pedidos.consulta_item (pedido_item_id);
CREATE INDEX ix_consulta_item_usuario_pregunta ON pedidos.consulta_item (usuario_pregunta_id);
CREATE INDEX ix_consulta_item_usuario_respuesta ON pedidos.consulta_item (usuario_respuesta_id);
CREATE INDEX ix_asignacion_item_pedido_item ON pedidos.asignacion_item (pedido_item_id);
CREATE INDEX ix_asignacion_item_usuario_asignado ON pedidos.asignacion_item (usuario_asignado_id);
CREATE INDEX ix_asignacion_item_usuario_asigna ON pedidos.asignacion_item (usuario_asigna_id);
CREATE INDEX ix_asignacion_item_usuario_retiro ON pedidos.asignacion_item (usuario_retiro_id);
CREATE INDEX ix_historial_estado_item_pedido_item ON pedidos.historial_estado_item (pedido_item_id);
CREATE INDEX ix_historial_estado_item_usuario ON pedidos.historial_estado_item (usuario_id);
CREATE INDEX ix_historial_estado_item_despacho ON pedidos.historial_estado_item (despacho_id);
CREATE INDEX ix_despacho_vehiculo ON pedidos.despacho (vehiculo_id);
CREATE INDEX ix_despacho_chofer ON pedidos.despacho (chofer_id);
CREATE INDEX ix_despacho_usuario_anulacion ON pedidos.despacho (usuario_anulacion_id);
CREATE INDEX ix_despacho_usuario_registro ON pedidos.despacho (usuario_registro_id);
CREATE INDEX ix_despacho_detalle_pedido_item ON pedidos.despacho_detalle (pedido_item_id);
CREATE INDEX ix_despacho_detalle_orden_mantenimiento ON pedidos.despacho_detalle (orden_mantenimiento_id);
CREATE INDEX ix_despacho_detalle_usuario_recepcion ON pedidos.despacho_detalle (usuario_recepcion_id);
CREATE INDEX ix_equipo_tipo_equipo ON pedidos.equipo (tipo_equipo_id);
CREATE INDEX ix_equipo_usuario_creacion ON pedidos.equipo (usuario_creacion_id);
CREATE INDEX ix_orden_mantenimiento_equipo ON pedidos.orden_mantenimiento (equipo_id);
CREATE INDEX ix_orden_mantenimiento_taller_externo ON pedidos.orden_mantenimiento (taller_externo_id);
CREATE INDEX ix_orden_mantenimiento_usuario_reporta ON pedidos.orden_mantenimiento (usuario_reporta_id);
CREATE INDEX ix_historial_estado_orden_orden_mantenimiento ON pedidos.historial_estado_orden (orden_mantenimiento_id);
CREATE INDEX ix_historial_estado_orden_usuario ON pedidos.historial_estado_orden (usuario_id);
CREATE INDEX ix_historial_estado_orden_usuario_responsable ON pedidos.historial_estado_orden (usuario_responsable_id);
CREATE INDEX ix_historial_estado_orden_despacho ON pedidos.historial_estado_orden (despacho_id);
CREATE INDEX ix_historial_estado_orden_taller_externo ON pedidos.historial_estado_orden (taller_externo_id);
CREATE INDEX ix_evento_auditoria_usuario ON pedidos.evento_auditoria (usuario_id);
CREATE INDEX ix_notificacion_usuario_destino ON pedidos.notificacion (usuario_destino_id);
CREATE INDEX ix_notificacion_pedido ON pedidos.notificacion (pedido_id);
CREATE INDEX ix_notificacion_despacho ON pedidos.notificacion (despacho_id);
CREATE INDEX ix_notificacion_orden_mantenimiento ON pedidos.notificacion (orden_mantenimiento_id);

-- Nombres únicos de catálogo sin distinguir mayúsculas, tildes ni espacios (HT01 CA4.3, CA5.2).
CREATE UNIQUE INDEX ux_unidad_medida_nombre ON pedidos.unidad_medida (pedidos.normalizar(nombre));
CREATE UNIQUE INDEX ux_categoria_item_nombre ON pedidos.categoria_item (pedidos.normalizar(nombre));
CREATE UNIQUE INDEX ux_item_catalogo_nombre ON pedidos.item_catalogo (pedidos.normalizar(nombre));
CREATE UNIQUE INDEX ux_motivo_no_envio_nombre ON pedidos.motivo_no_envio (pedidos.normalizar(nombre));
CREATE UNIQUE INDEX ux_frente_area_nombre ON pedidos.frente_area (pedidos.normalizar(nombre));
CREATE UNIQUE INDEX ux_tipo_equipo_nombre ON pedidos.tipo_equipo (pedidos.normalizar(nombre));
CREATE UNIQUE INDEX ux_tipo_vehiculo_nombre ON pedidos.tipo_vehiculo (pedidos.normalizar(nombre));
CREATE UNIQUE INDEX ux_taller_externo_nombre ON pedidos.taller_externo (pedidos.normalizar(nombre));

-- Unicidad condicional (reglas de negocio expresadas en la base)
CREATE UNIQUE INDEX ux_orden_abierta_por_equipo ON pedidos.orden_mantenimiento (equipo_id)
    WHERE estado NOT IN ('EN_OPERACION', 'DADO_DE_BAJA');   -- RN26
CREATE UNIQUE INDEX ux_asignacion_vigente ON pedidos.asignacion_item (pedido_item_id, usuario_asignado_id)
    WHERE fecha_retiro IS NULL;                                -- RF17
CREATE UNIQUE INDEX ux_consulta_abierta ON pedidos.consulta_item (pedido_item_id) WHERE respuesta IS NULL;  -- una pregunta abierta por ítem
CREATE UNIQUE INDEX ux_equipo_codigo_interno ON pedidos.equipo (pedidos.normalizar(codigo_interno)) WHERE codigo_interno IS NOT NULL;
CREATE UNIQUE INDEX ux_equipo_numero_serie ON pedidos.equipo (pedidos.normalizar(numero_serie)) WHERE numero_serie IS NOT NULL;
CREATE UNIQUE INDEX ux_chofer_dni ON pedidos.chofer (dni) WHERE dni IS NOT NULL;

-- Consultas frecuentes: bandejas, búsquedas y reportes (RF13, RF14, RF46, RF51)
CREATE INDEX ix_pedido_estado_fecha ON pedidos.pedido (estado, fecha_registro DESC);
CREATE INDEX ix_pedido_fecha_necesaria ON pedidos.pedido (fecha_necesaria);
CREATE INDEX ix_pedido_item_estado ON pedidos.pedido_item (estado);
CREATE INDEX ix_pedido_item_postergado ON pedidos.pedido_item (fecha_prevista) WHERE estado = 'POSTERGADO';
CREATE INDEX ix_pedido_item_descripcion_trgm ON pedidos.pedido_item USING gin (pedidos.normalizar(descripcion) gin_trgm_ops);
CREATE INDEX ix_item_catalogo_nombre_trgm ON pedidos.item_catalogo USING gin (pedidos.normalizar(nombre) gin_trgm_ops) WHERE activo;
CREATE INDEX ix_despacho_vehiculo_salida ON pedidos.despacho (vehiculo_id, fecha_hora_salida DESC);
CREATE INDEX ix_despacho_estado ON pedidos.despacho (estado, fecha_hora_salida DESC);
CREATE INDEX ix_despacho_detalle_pendiente ON pedidos.despacho_detalle (despacho_id) WHERE estado_recepcion = 'PENDIENTE';
CREATE INDEX ix_orden_estado ON pedidos.orden_mantenimiento (estado, fecha_reporte DESC);
CREATE INDEX ix_historial_item_fecha ON pedidos.historial_estado_item (pedido_item_id, fecha_hora);
CREATE INDEX ix_historial_orden_fecha ON pedidos.historial_estado_orden (orden_mantenimiento_id, fecha_hora);
CREATE INDEX ix_historial_pedido_fecha ON pedidos.historial_estado_pedido (pedido_id, fecha_hora);
CREATE INDEX ix_auditoria_entidad ON pedidos.evento_auditoria (entidad, entidad_id);
CREATE INDEX ix_auditoria_usuario_fecha ON pedidos.evento_auditoria (usuario_id, fecha_hora DESC);
CREATE INDEX ix_auditoria_fecha ON pedidos.evento_auditoria (fecha_hora DESC);
CREATE INDEX ix_auditoria_codigo ON pedidos.evento_auditoria (codigo_entidad) WHERE codigo_entidad IS NOT NULL;
CREATE INDEX ix_notificacion_no_leida ON pedidos.notificacion (usuario_destino_id, fecha_creacion DESC) WHERE fecha_lectura IS NULL;
CREATE INDEX ix_notificacion_push_pendiente ON pedidos.notificacion (fecha_creacion) WHERE estado_envio = 'PENDIENTE';
