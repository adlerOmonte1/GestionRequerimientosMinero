#!/bin/bash
# Solo desarrollo. Crea el esquema pedidos, los roles y las tablas simuladas de la tesis
# con los scripts del D07. Las tablas del esquema pedidos las crean las migraciones de Django.
set -euo pipefail
psql -v ON_ERROR_STOP=1 -U "$POSTGRES_USER" -d "$POSTGRES_DB" \
     -v clave_propietario="$DB_MIGRATION_PASSWORD" -v clave_app="$DB_PASSWORD" \
     -f /scripts-sql/00_esquema_y_roles.sql
psql -v ON_ERROR_STOP=1 -U "$POSTGRES_USER" -d "$POSTGRES_DB" \
     -f /scripts-sql/01_tablas_publicas_desarrollo.sql
