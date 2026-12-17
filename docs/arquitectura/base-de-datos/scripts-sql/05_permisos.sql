-- =====================================================================
-- Sistema web de gestión de requerimientos mina–oficina (CONSMIN E.I.R.L.)
-- D07 Diseño de base de datos · Permisos del usuario de la aplicación
-- PostgreSQL 16 · esquema «pedidos» · Autor: Adler Omonte Sánchez · v1.0 · 16/12/2026
-- Generado a partir de la definición única del esquema (fuentes/esquema.py).
-- Ejecutar como pedidos_propietario, después de los scripts 02 a 04.
-- =====================================================================

-- La aplicación nunca elimina filas (baja lógica, RN19): pedidos_app no recibe DELETE en ninguna tabla.
GRANT SELECT, INSERT, UPDATE ON ALL TABLES IN SCHEMA pedidos TO pedidos_app;
GRANT USAGE, SELECT ON ALL SEQUENCES IN SCHEMA pedidos TO pedidos_app;
GRANT EXECUTE ON ALL FUNCTIONS IN SCHEMA pedidos TO pedidos_app;

-- Auditoría e historiales: solo lectura e inserción (RF44, RNF12, HT02 CA4).
REVOKE UPDATE, DELETE, TRUNCATE ON pedidos.historial_estado_pedido, pedidos.historial_estado_item, pedidos.historial_estado_orden, pedidos.evento_auditoria FROM pedidos_app;

-- Las tablas propias de Django (migraciones, sesiones, django-axes) se crean también en «pedidos»
-- y sí necesitan DELETE (sesiones vencidas e intentos de acceso); se otorga después del primer migrate:
-- GRANT DELETE ON pedidos.django_session, pedidos.axes_accessattempt TO pedidos_app;
