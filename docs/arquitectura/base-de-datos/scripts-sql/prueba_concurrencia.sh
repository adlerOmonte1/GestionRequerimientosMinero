#!/bin/bash
# Prueba de concurrencia de los códigos correlativos (D07 §13, HT02 CA2): 40 transacciones simultáneas
# piden un código DES; deben salir 40 códigos distintos y consecutivos. Uso: prueba_concurrencia.sh <base>
B=${1:-pedidos_prueba}; export PGPASSWORD=prueba_app
for i in $(seq 1 40); do
  psql -h /tmp/pg -p 5433 -U pedidos_app -d $B -At -c "SELECT pedidos.siguiente_correlativo('DES', '2026-12-16')" &
done > /tmp/codigos.txt; wait
echo "códigos: $(wc -l < /tmp/codigos.txt) · distintos: $(sort -u /tmp/codigos.txt | wc -l) · $(sort /tmp/codigos.txt | head -1) a $(sort /tmp/codigos.txt | tail -1)"
PGPASSWORD=prueba_prop psql -h /tmp/pg -p 5433 -U pedidos_propietario -d $B -qc "DELETE FROM pedidos.contador_correlativo WHERE prefijo = 'DES'"
