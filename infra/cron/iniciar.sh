#!/bin/sh
# Arranca cron en el contenedor de las tareas. cron no hereda las variables del contenedor: se
# guardan, con permisos solo para root, y cada tarea las carga.
set -eu
umask 077
export -p > /run/entorno-de-las-tareas.sh
crontab /cron/tareas.crontab
exec cron -f
