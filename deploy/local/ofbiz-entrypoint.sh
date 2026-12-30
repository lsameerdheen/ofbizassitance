#!/usr/bin/env bash
# OFBiz container entrypoint for Local Docker deployment (skill v1.1.0 3.2, R4, R5).
# - Configures localpostgres{,olap,tenant} -> jdbc:postgresql://postgres:5432/<db> (user ofbiz)
# - Runs `gradlew loadAll` ONLY on an uninitialized database (or OFBIZ_FORCE_LOAD_DATA=1)
# - Starts OFBiz with `gradlew ofbiz`
set -euo pipefail

OFBIZ_HOME="${OFBIZ_HOME:-/ofbiz}"
cd "$OFBIZ_HOME"

PG_HOST="${OFBIZ_POSTGRES_HOST:-postgres}"
PG_PORT="${OFBIZ_POSTGRES_PORT:-5432}"
DB_USER="${OFBIZ_DB_USER:-ofbiz}"
DB_PASS="${OFBIZ_DB_PASSWORD:?OFBIZ_DB_PASSWORD must be set (via .env)}"
DB_NAME="${OFBIZ_DB_NAME:-ofbiz}"
OLAP_DB="${OFBIZ_OLAP_DB:-ofbizolap}"
TENANT_DB="${OFBIZ_TENANT_DB:-ofbiztenant}"

render_entityengine() {
  local template="$OFBIZ_HOME/docker/templates/postgres-entityengine.xml"
  if [ ! -f "$template" ]; then
    echo "ERROR: entityengine template not found: $template" >&2
    exit 1
  fi
  for dest in \
    "$OFBIZ_HOME/framework/entity/config/entityengine.xml" \
    "$OFBIZ_HOME/build/resources/main/entityengine.xml"; do
    mkdir -p "$(dirname "$dest")"
    sed \
      -e "s|@HOST@|${PG_HOST}:${PG_PORT}|g" \
      -e "s|@OFBIZ_DB@|${DB_NAME}|g" \
      -e "s|@OFBIZ_USERNAME@|${DB_USER}|g" \
      -e "s|@OFBIZ_PASSWORD@|${DB_PASS}|g" \
      -e "s|@OLAP_DB@|${OLAP_DB}|g" \
      -e "s|@OLAP_USERNAME@|${DB_USER}|g" \
      -e "s|@OLAP_PASSWORD@|${DB_PASS}|g" \
      -e "s|@TENANT_DB@|${TENANT_DB}|g" \
      -e "s|@TENANT_USERNAME@|${DB_USER}|g" \
      -e "s|@TENANT_PASSWORD@|${DB_PASS}|g" \
      "$template" > "$dest"
  done
  echo "Configured entityengine datasources -> jdbc:postgresql://${PG_HOST}:${PG_PORT}/{${DB_NAME},${OLAP_DB},${TENANT_DB}} (user ${DB_USER})."
}

render_entityengine

export PGPASSWORD="$DB_PASS"
echo "Waiting for PostgreSQL at ${PG_HOST}:${PG_PORT}..."
until psql -h "$PG_HOST" -p "$PG_PORT" -U "$DB_USER" -d "$DB_NAME" -tAc "SELECT 1" >/dev/null 2>&1; do
  sleep 3
done
echo "PostgreSQL is reachable."

SEEDED="$(psql -h "$PG_HOST" -p "$PG_PORT" -U "$DB_USER" -d "$DB_NAME" -tAc \
  "SELECT CASE WHEN to_regclass('public.status_item') IS NULL THEN 0 ELSE (SELECT count(*) FROM public.status_item) END" \
  2>/dev/null | tr -d '[:space:]' || true)"

if [ "${OFBIZ_FORCE_LOAD_DATA:-0}" = "1" ] || [ -z "$SEEDED" ] || [ "$SEEDED" = "0" ]; then
  echo "Database has no OFBiz seed data (status_item=${SEEDED:-0}); running 'gradlew loadAll'..."
  ./gradlew --no-daemon --console=plain loadAll
  echo "Data load (loadAll) completed."
else
  echo "OFBiz data already present (status_item count=${SEEDED}); skipping loadAll (idempotent)."
fi

# Allow demo admin login using OFBIZ_PASSWORD if explicitly requested via OFBIZ_RESET_ADMIN=1
echo "Starting OFBiz via 'gradlew ofbiz'..."
exec ./gradlew --no-daemon --console=plain ofbiz
