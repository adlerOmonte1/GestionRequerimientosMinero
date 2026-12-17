#!/bin/bash
# Permisos de pedidos_app sobre las tablas que ya crearon las migraciones (D07, script 05).
# Se corre después de cada migrate: `make migrate` lo hace solo.
#
# 1. SELECT, INSERT y UPDATE en todas las tablas; uso de secuencias; ejecución de funciones.
# 2. Las tablas de solo inserción (auditoría e historiales) pierden UPDATE, DELETE y TRUNCATE (HT02 CA4,
#    RNF12). Se aplica a cada una que ya exista: las de historial llegan con M02, M03 y M06.
# 3. DELETE solo sobre django_session, para limpiar sesiones vencidas (nota del script 05).
set -euo pipefail
cd "$(dirname "$0")/../.."
set -a; source .env; set +a

psql_como_propietario() {
  docker compose exec -T -e PGPASSWORD="$DB_MIGRATION_PASSWORD" db \
    psql -v ON_ERROR_STOP=1 -q -h localhost -U "$DB_MIGRATION_USER" -d "$DB_NAME" "$@"
}

psql_como_propietario -c "
GRANT SELECT, INSERT, UPDATE ON ALL TABLES IN SCHEMA pedidos TO pedidos_app;
GRANT USAGE, SELECT ON ALL SEQUENCES IN SCHEMA pedidos TO pedidos_app;
GRANT EXECUTE ON ALL FUNCTIONS IN SCHEMA pedidos TO pedidos_app;"

for tabla in evento_auditoria historial_estado_pedido historial_estado_item historial_estado_orden; do
  existe=$(psql_como_propietario -tA -c "SELECT to_regclass('pedidos.$tabla') IS NOT NULL")
  if [ "$existe" = "t" ]; then
    psql_como_propietario -c "REVOKE UPDATE, DELETE, TRUNCATE ON pedidos.$tabla FROM pedidos_app;"
    echo "Solo inserción para pedidos_app: $tabla"
  fi
done

psql_como_propietario -c "GRANT DELETE ON pedidos.django_session TO pedidos_app;"
echo "Permisos del D07 (script 05) aplicados."
