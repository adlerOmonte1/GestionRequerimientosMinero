#!/bin/bash
# Aplica los permisos de pedidos_app sobre las tablas que ya existen (D07 script 05).
# El REVOKE del script 05 nombra las tablas de auditoría e historial: mientras no existan
# (antes de las apps auditoria, atencion, despachos y mantenimiento) solo se aplican los GRANT.
# Se corre después de cada migrate: make migrate lo hace solo.
set -euo pipefail
cd "$(dirname "$0")/../.."
set -a; source .env; set +a

psql_db() {
  docker compose exec -T -e PGPASSWORD="$DB_MIGRATION_PASSWORD" db \
    psql -v ON_ERROR_STOP=1 -q -h localhost -U "$DB_MIGRATION_USER" -d "$DB_NAME" "$@"
}

faltan=$(psql_db -tA -c "SELECT count(*) FROM unnest(ARRAY['historial_estado_pedido','historial_estado_item','historial_estado_orden','evento_auditoria']) t WHERE to_regclass('pedidos.'||t) IS NULL")
if [ "$faltan" = "0" ]; then
  psql_db -f /scripts-sql/05_permisos.sql
  echo "Permisos del D07 (script 05) aplicados."
else
  psql_db -c "GRANT SELECT, INSERT, UPDATE ON ALL TABLES IN SCHEMA pedidos TO pedidos_app; GRANT USAGE, SELECT ON ALL SEQUENCES IN SCHEMA pedidos TO pedidos_app; GRANT EXECUTE ON ALL FUNCTIONS IN SCHEMA pedidos TO pedidos_app;"
  echo "Permisos básicos aplicados; faltan $faltan tabla(s) de auditoría para el REVOKE completo del script 05."
fi
