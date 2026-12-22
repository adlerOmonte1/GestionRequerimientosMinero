#!/bin/sh
# Corre un comando de Django desde cron. Su salida se ve con `docker compose logs cron`.
# Uso: correr.sh alertas_por_plazo
. /run/entorno-de-las-tareas.sh
cd /app && python manage.py "$1" >> /proc/1/fd/1 2>&1
