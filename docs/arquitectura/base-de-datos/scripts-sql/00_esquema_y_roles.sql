-- =====================================================================
-- Sistema web de gestión de requerimientos mina–oficina (CONSMIN E.I.R.L.)
-- D07 Diseño de base de datos · Esquema, extensiones y roles
-- PostgreSQL 16 · esquema «pedidos» · Autor: Adler Omonte Sánchez · v1.0 · 16/12/2026
-- Generado a partir de la definición única del esquema (fuentes/esquema.py).
-- Ejecutar con psql y ON_ERROR_STOP=1.
-- =====================================================================

-- Ejecutar una sola vez, con un usuario administrador, conectado a la base que ya usa la tesis LogisticaMinera.
-- Las contraseñas se pasan como variables de psql, nunca se escriben en el script:
--   psql -v ON_ERROR_STOP=1 -v clave_propietario='...' -v clave_app='...' -d <base> -f 00_esquema_y_roles.sql
-- pedidos_propietario: dueño del esquema; lo usa el despliegue para aplicar las migraciones de Django.
-- pedidos_app: usuario con el que trabaja la API en producción (sin UPDATE ni DELETE sobre la auditoría).

CREATE ROLE pedidos_propietario LOGIN PASSWORD :'clave_propietario';
CREATE ROLE pedidos_app LOGIN PASSWORD :'clave_app';

CREATE SCHEMA IF NOT EXISTS pedidos AUTHORIZATION pedidos_propietario;
COMMENT ON SCHEMA pedidos IS 'Sistema web de gestión de requerimientos mina–oficina. Las tablas de la tesis siguen en public.';

-- Extensiones de confianza (PostgreSQL 13+): búsqueda sin tildes y por similitud (RF07, RF46).
CREATE EXTENSION IF NOT EXISTS unaccent WITH SCHEMA public;
CREATE EXTENSION IF NOT EXISTS pg_trgm  WITH SCHEMA public;

GRANT USAGE ON SCHEMA public TO pedidos_propietario, pedidos_app;
GRANT USAGE ON SCHEMA pedidos TO pedidos_app;
ALTER ROLE pedidos_propietario SET search_path = pedidos, public;
ALTER ROLE pedidos_app         SET search_path = pedidos, public;
ALTER ROLE pedidos_propietario SET timezone = 'America/Lima';
ALTER ROLE pedidos_app         SET timezone = 'America/Lima';

-- Tablas de la tesis: lectura de rol; lectura y escritura de usuario para la gestión de usuarios (RF03).
-- Se otorga cuando las tablas existen (en desarrollo, después del script 01).
