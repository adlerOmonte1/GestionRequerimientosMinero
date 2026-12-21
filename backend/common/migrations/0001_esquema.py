"""Esquema pedidos (D07, script 00): todas las tablas del sistema viven en él.

En las bases ya preparadas con el script 00 (desarrollo y producción) el esquema ya existe y este paso
no hace nada; en una base nueva (la de las pruebas) lo crea.

Las funciones compartidas del script 03 llegan con la app que las usa: `pedidos.normalizar` con
catálogos y `pedidos.rechazar_cambio` con auditoría.
"""

from django.db import migrations


# Se pregunta primero si existe: CREATE SCHEMA IF NOT EXISTS exige el permiso CREATE sobre la base
# aunque el esquema ya exista, y pedidos_propietario no lo tiene (lo crea el script 00).
CREAR_ESQUEMA_SI_FALTA = """
DO $$
BEGIN
    IF NOT EXISTS (SELECT 1 FROM pg_namespace WHERE nspname = 'pedidos') THEN
        CREATE SCHEMA pedidos;
    END IF;
END $$;
"""


class Migration(migrations.Migration):
    initial = True
    dependencies: list = []

    operations = [
        migrations.RunSQL(CREAR_ESQUEMA_SI_FALTA, reverse_sql=migrations.RunSQL.noop),
    ]
