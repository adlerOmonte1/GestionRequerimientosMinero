"""Los tres perfiles del sistema (RF02).

Copia literal del script 06_datos_iniciales.sql del D07: los valores no se escriben a mano en Python.
"""

from django.db import migrations

ROLES = """
INSERT INTO pedidos.rol (nombre) VALUES ('UNIDAD_MINERA'), ('OFICINA'), ('ADMINISTRADOR');
"""


class Migration(migrations.Migration):
    dependencies = [('cuentas', '0001_initial')]

    operations = [migrations.RunSQL(ROLES, reverse_sql="DELETE FROM pedidos.rol;")]
