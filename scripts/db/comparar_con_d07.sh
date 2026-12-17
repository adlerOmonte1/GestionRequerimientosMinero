#!/bin/bash
# Compara las tablas indicadas entre la base local (creada por las migraciones de Django) y una base de
# referencia creada con los scripts 00 y 02 a 06 del D07 en un contenedor temporal. Skill modelos-desde-er.
#
# Uso: scripts/db/comparar_con_d07.sh rol,usuario,unidad_medida
# Sale con código 0 si no hay diferencias y 1 si las hay (las muestra con diff).
#
# Diferencias que no se comparan, a propósito: el nombre y la acción de las llaves foráneas. Django las
# nombra a su manera y las crea DEFERRABLE con ON DELETE NO ACTION, y aplica PROTECT en la aplicación;
# el D07 las nombra fk_* con ON DELETE RESTRICT. En ambos casos no se puede borrar un registro referido.
set -euo pipefail
cd "$(dirname "$0")/../.."
set -a; source .env; set +a
TABLAS="${1:?Indica las tablas separadas por comas, por ejemplo rol,usuario}"
SQL_D07="$PWD/docs/arquitectura/base-de-datos/scripts-sql"
CONSULTA="$PWD/scripts/db/estructura_de_tablas.sql"
SALIDA="$(mktemp -d)"
CONTENEDOR="referencia-d07-$$"
trap 'docker rm -f "$CONTENEDOR" >/dev/null 2>&1 || true; rm -rf "$SALIDA"' EXIT

echo "Creando la base de referencia con los scripts del D07…"
docker run -d --name "$CONTENEDOR" -e POSTGRES_PASSWORD=referencia -e TZ=America/Lima -v "$SQL_D07":/sql:ro postgres:16 >/dev/null
for _ in $(seq 1 40); do docker exec "$CONTENEDOR" pg_isready -U postgres >/dev/null 2>&1 && break; sleep 1; done
sleep 2
docker exec "$CONTENEDOR" psql -q -U postgres -c "CREATE DATABASE referencia"
docker exec "$CONTENEDOR" psql -v ON_ERROR_STOP=1 -q -U postgres -d referencia \
  -v clave_propietario=referencia -v clave_app=referencia -f /sql/00_esquema_y_roles.sql
for script in 02_tablas 03_funciones_y_disparadores 04_indices 05_permisos 06_datos_iniciales; do
  docker exec -e PGPASSWORD=referencia "$CONTENEDOR" psql -v ON_ERROR_STOP=1 -q -h localhost \
    -U pedidos_propietario -d referencia -f "/sql/$script.sql" >/dev/null
done

docker exec -i "$CONTENEDOR" psql -tA -q -U postgres -d referencia -v tablas="$TABLAS" < "$CONSULTA" > "$SALIDA/d07.txt"
docker compose exec -T db psql -tA -q -U "$POSTGRES_USER" -d "$DB_NAME" -v tablas="$TABLAS" < "$CONSULTA" > "$SALIDA/migraciones.txt"

echo "Líneas comparadas: D07 $(wc -l < "$SALIDA/d07.txt"), migraciones $(wc -l < "$SALIDA/migraciones.txt")"
if diff -u "$SALIDA/d07.txt" "$SALIDA/migraciones.txt" --label "D07 (scripts SQL)" --label "migraciones de Django"; then
  echo "Sin diferencias: las migraciones crean exactamente lo que define el D07."
else
  echo "Hay diferencias (arriba). Se corrige el modelo o se documenta con la skill actualizar-docs."
  exit 1
fi
