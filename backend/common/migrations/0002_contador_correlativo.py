"""Contador de los códigos PED, DES y MAN y la función que entrega el siguiente (D07, RN18)."""

from django.db import migrations, models


# Copia literal de 03_funciones_y_disparadores.sql del D07. Bloquea la fila del contador hasta el
# COMMIT: dos pedidos simultáneos nunca reciben el mismo número y un ROLLBACK no deja huecos.
FUNCION_SIGUIENTE_CORRELATIVO = """
CREATE OR REPLACE FUNCTION pedidos.siguiente_correlativo(p_prefijo varchar, p_momento timestamptz DEFAULT now())
RETURNS varchar LANGUAGE plpgsql AS $$
DECLARE
    v_anio  smallint := extract(year FROM p_momento AT TIME ZONE 'America/Lima');
    v_valor integer;
BEGIN
    INSERT INTO pedidos.contador_correlativo (prefijo, anio, ultimo_valor)
    VALUES (p_prefijo, v_anio, 0)
    ON CONFLICT (prefijo, anio) DO NOTHING;

    SELECT ultimo_valor + 1 INTO v_valor
      FROM pedidos.contador_correlativo
     WHERE prefijo = p_prefijo AND anio = v_anio
       FOR UPDATE;

    IF v_valor > 99999 THEN
        RAISE EXCEPTION 'Se agotó la serie % del año %', p_prefijo, v_anio;
    END IF;

    UPDATE pedidos.contador_correlativo SET ultimo_valor = v_valor
     WHERE prefijo = p_prefijo AND anio = v_anio;

    RETURN format('%s-%s-%s', p_prefijo, v_anio, lpad(v_valor::text, 5, '0'));
END $$;
"""

class Migration(migrations.Migration):

    initial = True

    dependencies = [
        ('core', '0001_esquema'),
    ]

    operations = [
        migrations.CreateModel(
            name='ContadorCorrelativo',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('prefijo', models.CharField(choices=[('PED', 'Pedido'), ('DES', 'Despacho'), ('MAN', 'Mantenimiento')], max_length=3, verbose_name='Prefijo')),
                ('anio', models.SmallIntegerField(verbose_name='Año')),
                ('ultimo_valor', models.IntegerField(db_default=0, default=0, verbose_name='Último valor')),
            ],
            options={
                'verbose_name': 'Contador de correlativos',
                'verbose_name_plural': 'Contadores de correlativos',
                'db_table': 'contador_correlativo',
                'constraints': [models.CheckConstraint(condition=models.Q(('prefijo__in', ['PED', 'DES', 'MAN'])), name='ck_contador_correlativo_prefijo'), models.CheckConstraint(condition=models.Q(('anio__gte', 2026), ('anio__lte', 2100)), name='ck_contador_correlativo_anio'), models.CheckConstraint(condition=models.Q(('ultimo_valor__gte', 0), ('ultimo_valor__lte', 99999)), name='ck_contador_correlativo_ultimo_valor'), models.UniqueConstraint(fields=('prefijo', 'anio'), name='uq_contador_correlativo_prefijo_anio')],
            },
        ),
        migrations.RunSQL(
            FUNCION_SIGUIENTE_CORRELATIVO,
            reverse_sql="DROP FUNCTION pedidos.siguiente_correlativo(varchar, timestamptz);",
        ),
    ]
