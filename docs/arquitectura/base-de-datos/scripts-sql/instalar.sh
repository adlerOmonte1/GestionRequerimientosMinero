#!/bin/bash
# Instala el esquema en una base de prueba desde cero. Uso: instalar.sh <dir_sql> <base>
set -e
D=$1; B=$2
psql -v ON_ERROR_STOP=1 -q -d postgres -c "DROP DATABASE IF EXISTS $B" -c "DROP ROLE IF EXISTS pedidos_app" -c "DROP ROLE IF EXISTS pedidos_propietario" -c "CREATE DATABASE $B"
psql -v ON_ERROR_STOP=1 -q -d $B -v clave_propietario=prueba_prop -v clave_app=prueba_app -f $D/00_esquema_y_roles.sql
psql -v ON_ERROR_STOP=1 -q -d $B -f $D/01_tablas_publicas_desarrollo.sql
for f in 02_tablas 03_funciones_y_disparadores 04_indices 05_permisos 06_datos_iniciales; do
  PGPASSWORD=prueba_prop psql -v ON_ERROR_STOP=1 -q -h /tmp/pg -U pedidos_propietario -d $B -f $D/$f.sql
done
echo "INSTALACION OK"
