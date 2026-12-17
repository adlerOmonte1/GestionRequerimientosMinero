#!/bin/bash
# Solo desarrollo. Crea el esquema pedidos, sus roles y las extensiones con el script 00 del D07.
# Las tablas las crean las migraciones de Django (make migrate).
set -euo pipefail
psql -v ON_ERROR_STOP=1 -U "$POSTGRES_USER" -d "$POSTGRES_DB" \
     -v clave_propietario="$DB_MIGRATION_PASSWORD" -v clave_app="$DB_PASSWORD" \
     -f /scripts-sql/00_esquema_y_roles.sql
