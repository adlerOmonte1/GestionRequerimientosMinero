"""Tablas de los catálogos, los parámetros, los vehículos y los conductores (D07).

Antes de las tablas llegan dos cosas del D07 que sus índices necesitan: las extensiones `unaccent` y
`pg_trgm` (script 00) y la función `pedidos.normalizar` (script 03), que compara textos sin
mayúsculas, tildes ni espacios de más (CU-01.4 CA4.3, CU-01.5 CA5.2).
"""

import apps.catalogos.models.normalizar
import django.db.models.deletion
import django.db.models.functions.datetime
import django.db.models.functions.text
from django.conf import settings
from django.db import migrations, models


# En desarrollo y producción las extensiones ya las creó el script 00 (las crea quien administra la
# base; pedidos_propietario no puede). En una base nueva, la de las pruebas, se crean aquí.
CREAR_EXTENSIONES_SI_FALTAN = """
DO $$
BEGIN
    IF NOT EXISTS (SELECT 1 FROM pg_extension WHERE extname = 'unaccent') THEN
        CREATE EXTENSION unaccent SCHEMA public;
    END IF;
    IF NOT EXISTS (SELECT 1 FROM pg_extension WHERE extname = 'pg_trgm') THEN
        CREATE EXTENSION pg_trgm SCHEMA public;
    END IF;
END $$;
"""

# Copia literal de pedidos.normalizar en 03_funciones_y_disparadores.sql del D07.
FUNCION_NORMALIZAR = r"""
CREATE OR REPLACE FUNCTION pedidos.normalizar(p_texto text)
RETURNS text LANGUAGE sql IMMUTABLE PARALLEL SAFE STRICT AS $$
    SELECT lower(regexp_replace(btrim(public.unaccent('public.unaccent'::regdictionary, p_texto)), '\s+', ' ', 'g'))
$$;
COMMENT ON FUNCTION pedidos.normalizar(text) IS 'Texto en minúsculas, sin tildes y con espacios simples, para unicidad y búsqueda.';
"""

# Copia literal del índice de 04_indices.sql: sugiere ítems por parte del texto, solo los activos.
INDICE_BUSQUEDA_DE_ITEMS = """
CREATE INDEX ix_item_catalogo_nombre_trgm ON pedidos.item_catalogo
    USING gin (pedidos.normalizar(nombre) gin_trgm_ops) WHERE activo;
"""


class Migration(migrations.Migration):

    initial = True

    dependencies = [
        ("core", "0001_esquema"),
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
    ]

    operations = [
        migrations.RunSQL(CREAR_EXTENSIONES_SI_FALTAN, reverse_sql=migrations.RunSQL.noop),
        migrations.RunSQL(FUNCION_NORMALIZAR, reverse_sql="DROP FUNCTION pedidos.normalizar(text);"),
        migrations.CreateModel(
            name='CategoriaItem',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('nombre', models.CharField(max_length=80, verbose_name='Nombre')),
                ('activo', models.BooleanField(db_default=True, default=True, verbose_name='Activo')),
                ('fecha_creacion', models.DateTimeField(db_default=django.db.models.functions.datetime.Now(), verbose_name='Fecha de creación')),
            ],
            options={
                'verbose_name': 'Categoría de ítem',
                'verbose_name_plural': 'Categorías de ítem',
                'db_table': 'categoria_item',
                'ordering': ['nombre'],
                'constraints': [models.UniqueConstraint(apps.catalogos.models.normalizar.Normalizar('nombre'), name='ux_categoria_item_nombre')],
            },
        ),
        migrations.CreateModel(
            name='Chofer',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('nombres', models.CharField(max_length=80, verbose_name='Nombres')),
                ('apellidos', models.CharField(max_length=80, verbose_name='Apellidos')),
                ('dni', models.CharField(blank=True, max_length=8, null=True, verbose_name='DNI')),
                ('telefono', models.CharField(blank=True, max_length=15, null=True, verbose_name='Teléfono')),
                ('activo', models.BooleanField(db_default=True, default=True, verbose_name='Activo')),
                ('fecha_creacion', models.DateTimeField(db_default=django.db.models.functions.datetime.Now(), verbose_name='Fecha de creación')),
            ],
            options={
                'verbose_name': 'Conductor',
                'verbose_name_plural': 'Conductores',
                'db_table': 'chofer',
                'ordering': ['apellidos', 'nombres'],
                'constraints': [models.CheckConstraint(condition=models.Q(('dni__regex', '^[0-9]{8}$')), name='ck_chofer_dni'), models.UniqueConstraint(condition=models.Q(('dni__isnull', False)), fields=('dni',), name='ux_chofer_dni')],
            },
        ),
        migrations.CreateModel(
            name='FrenteArea',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('nombre', models.CharField(max_length=80, verbose_name='Nombre')),
                ('activo', models.BooleanField(db_default=True, default=True, verbose_name='Activo')),
                ('fecha_creacion', models.DateTimeField(db_default=django.db.models.functions.datetime.Now(), verbose_name='Fecha de creación')),
            ],
            options={
                'verbose_name': 'Frente o área',
                'verbose_name_plural': 'Frentes o áreas',
                'db_table': 'frente_area',
                'ordering': ['nombre'],
                'constraints': [models.UniqueConstraint(apps.catalogos.models.normalizar.Normalizar('nombre'), name='ux_frente_area_nombre')],
            },
        ),
        migrations.CreateModel(
            name='MotivoNoEnvio',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('nombre', models.CharField(max_length=80, verbose_name='Nombre')),
                ('orden', models.SmallIntegerField(db_default=0, default=0, verbose_name='Orden')),
                ('activo', models.BooleanField(db_default=True, default=True, verbose_name='Activo')),
                ('fecha_creacion', models.DateTimeField(db_default=django.db.models.functions.datetime.Now(), verbose_name='Fecha de creación')),
            ],
            options={
                'verbose_name': 'Motivo de no envío',
                'verbose_name_plural': 'Motivos de no envío',
                'db_table': 'motivo_no_envio',
                'ordering': ['orden', 'nombre'],
                'constraints': [models.UniqueConstraint(apps.catalogos.models.normalizar.Normalizar('nombre'), name='ux_motivo_no_envio_nombre')],
            },
        ),
        migrations.CreateModel(
            name='TallerExterno',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('nombre', models.CharField(max_length=120, verbose_name='Nombre')),
                ('telefono', models.CharField(blank=True, max_length=20, null=True, verbose_name='Teléfono')),
                ('direccion', models.CharField(blank=True, max_length=200, null=True, verbose_name='Dirección')),
                ('activo', models.BooleanField(db_default=True, default=True, verbose_name='Activo')),
                ('fecha_creacion', models.DateTimeField(db_default=django.db.models.functions.datetime.Now(), verbose_name='Fecha de creación')),
            ],
            options={
                'verbose_name': 'Taller externo',
                'verbose_name_plural': 'Talleres externos',
                'db_table': 'taller_externo',
                'ordering': ['nombre'],
                'constraints': [models.UniqueConstraint(apps.catalogos.models.normalizar.Normalizar('nombre'), name='ux_taller_externo_nombre')],
            },
        ),
        migrations.CreateModel(
            name='TipoEquipo',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('nombre', models.CharField(max_length=60, verbose_name='Nombre')),
                ('activo', models.BooleanField(db_default=True, default=True, verbose_name='Activo')),
                ('fecha_creacion', models.DateTimeField(db_default=django.db.models.functions.datetime.Now(), verbose_name='Fecha de creación')),
            ],
            options={
                'verbose_name': 'Tipo de equipo',
                'verbose_name_plural': 'Tipos de equipo',
                'db_table': 'tipo_equipo',
                'ordering': ['nombre'],
                'constraints': [models.UniqueConstraint(apps.catalogos.models.normalizar.Normalizar('nombre'), name='ux_tipo_equipo_nombre')],
            },
        ),
        migrations.CreateModel(
            name='TipoVehiculo',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('nombre', models.CharField(max_length=60, verbose_name='Nombre')),
                ('clase', models.CharField(choices=[('MENOR', 'Menor'), ('MAYOR', 'Mayor')], max_length=10, verbose_name='Clase')),
                ('activo', models.BooleanField(db_default=True, default=True, verbose_name='Activo')),
                ('fecha_creacion', models.DateTimeField(db_default=django.db.models.functions.datetime.Now(), verbose_name='Fecha de creación')),
            ],
            options={
                'verbose_name': 'Tipo de vehículo',
                'verbose_name_plural': 'Tipos de vehículo',
                'db_table': 'tipo_vehiculo',
                'ordering': ['nombre'],
                'constraints': [models.UniqueConstraint(apps.catalogos.models.normalizar.Normalizar('nombre'), name='ux_tipo_vehiculo_nombre'), models.CheckConstraint(condition=models.Q(('clase__in', ['MENOR', 'MAYOR'])), name='ck_tipo_vehiculo_clase')],
            },
        ),
        migrations.CreateModel(
            name='UnidadMedida',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('nombre', models.CharField(max_length=40, verbose_name='Nombre')),
                ('grupo', models.CharField(choices=[('CONTEO', 'Conteo'), ('EMPAQUE', 'Empaque'), ('PESO', 'Peso'), ('VOLUMEN', 'Volumen'), ('LONGITUD_SUPERFICIE', 'Longitud y superficie')], max_length=20, verbose_name='Grupo')),
                ('orden', models.SmallIntegerField(db_default=0, default=0, verbose_name='Orden')),
                ('activo', models.BooleanField(db_default=True, default=True, verbose_name='Activo')),
                ('fecha_creacion', models.DateTimeField(db_default=django.db.models.functions.datetime.Now(), verbose_name='Fecha de creación')),
            ],
            options={
                'verbose_name': 'Unidad de medida',
                'verbose_name_plural': 'Unidades de medida',
                'db_table': 'unidad_medida',
                'ordering': ['orden', 'nombre'],
                'constraints': [models.UniqueConstraint(apps.catalogos.models.normalizar.Normalizar('nombre'), name='ux_unidad_medida_nombre'), models.CheckConstraint(condition=models.Q(('grupo__in', ['CONTEO', 'EMPAQUE', 'PESO', 'VOLUMEN', 'LONGITUD_SUPERFICIE'])), name='ck_unidad_medida_grupo')],
            },
        ),
        migrations.CreateModel(
            name='ParametroSistema',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('clave', models.CharField(max_length=60, verbose_name='Clave')),
                ('valor', models.CharField(max_length=200, verbose_name='Valor')),
                ('tipo_dato', models.CharField(choices=[('ENTERO', 'Entero'), ('DECIMAL', 'Decimal'), ('TEXTO', 'Texto'), ('BOOLEANO', 'Booleano')], max_length=10, verbose_name='Tipo de dato')),
                ('descripcion', models.CharField(max_length=250, verbose_name='Descripción')),
                ('fecha_actualizacion', models.DateTimeField(db_default=django.db.models.functions.datetime.Now(), verbose_name='Última modificación')),
                ('usuario_actualizacion', models.ForeignKey(blank=True, db_index=False, null=True, on_delete=django.db.models.deletion.PROTECT, related_name='+', to=settings.AUTH_USER_MODEL, verbose_name='Modificado por')),
            ],
            options={
                'verbose_name': 'Parámetro del sistema',
                'verbose_name_plural': 'Parámetros del sistema',
                'db_table': 'parametro_sistema',
                'ordering': ['clave'],
                'indexes': [models.Index(fields=['usuario_actualizacion'], name='ix_parametro_sistema_usuario_actualizacion')],
                'constraints': [models.UniqueConstraint(fields=('clave',), name='uq_parametro_sistema_clave'), models.CheckConstraint(condition=models.Q(('tipo_dato__in', ['ENTERO', 'DECIMAL', 'TEXTO', 'BOOLEANO'])), name='ck_parametro_sistema_tipo_dato')],
            },
        ),
        migrations.CreateModel(
            name='ItemCatalogo',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('nombre', models.CharField(max_length=200, verbose_name='Descripción')),
                ('activo', models.BooleanField(db_default=True, default=True, verbose_name='Activo')),
                ('fecha_creacion', models.DateTimeField(db_default=django.db.models.functions.datetime.Now(), verbose_name='Fecha de creación')),
                ('categoria_item', models.ForeignKey(blank=True, db_index=False, null=True, on_delete=django.db.models.deletion.PROTECT, related_name='items', to='catalogos.categoriaitem', verbose_name='Categoría sugerida')),
                ('usuario_creacion', models.ForeignKey(blank=True, db_index=False, null=True, on_delete=django.db.models.deletion.PROTECT, related_name='+', to=settings.AUTH_USER_MODEL, verbose_name='Incorporado por')),
                ('unidad_medida', models.ForeignKey(blank=True, db_index=False, null=True, on_delete=django.db.models.deletion.PROTECT, related_name='items', to='catalogos.unidadmedida', verbose_name='Unidad sugerida')),
            ],
            options={
                'verbose_name': 'Ítem del catálogo',
                'verbose_name_plural': 'Ítems del catálogo',
                'db_table': 'item_catalogo',
                'ordering': ['nombre'],
                'indexes': [models.Index(fields=['unidad_medida'], name='ix_item_catalogo_unidad_medida'), models.Index(fields=['categoria_item'], name='ix_item_catalogo_categoria_item'), models.Index(fields=['usuario_creacion'], name='ix_item_catalogo_usuario_creacion')],
                'constraints': [models.UniqueConstraint(apps.catalogos.models.normalizar.Normalizar('nombre'), name='ux_item_catalogo_nombre')],
            },
        ),
        migrations.CreateModel(
            name='Vehiculo',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('placa', models.CharField(max_length=10, verbose_name='Placa')),
                ('titularidad', models.CharField(choices=[('PROPIO', 'Propio'), ('ALQUILADO', 'Alquilado'), ('TERCEROS', 'De terceros')], max_length=10, verbose_name='Titularidad')),
                ('propietario', models.CharField(blank=True, max_length=120, null=True, verbose_name='Propietario o empresa')),
                ('observacion', models.CharField(blank=True, max_length=250, null=True, verbose_name='Observación')),
                ('activo', models.BooleanField(db_default=True, default=True, verbose_name='Activo')),
                ('fecha_creacion', models.DateTimeField(db_default=django.db.models.functions.datetime.Now(), verbose_name='Fecha de creación')),
                ('fecha_actualizacion', models.DateTimeField(blank=True, null=True, verbose_name='Última modificación')),
                ('chofer_habitual', models.ForeignKey(db_index=False, on_delete=django.db.models.deletion.PROTECT, related_name='vehiculos', to='catalogos.chofer', verbose_name='Conductor habitual')),
                ('tipo_vehiculo', models.ForeignKey(db_index=False, on_delete=django.db.models.deletion.PROTECT, related_name='vehiculos', to='catalogos.tipovehiculo', verbose_name='Tipo de vehículo')),
            ],
            options={
                'verbose_name': 'Vehículo',
                'verbose_name_plural': 'Vehículos',
                'db_table': 'vehiculo',
                'ordering': ['placa'],
                'indexes': [models.Index(fields=['tipo_vehiculo'], name='ix_vehiculo_tipo_vehiculo'), models.Index(fields=['chofer_habitual'], name='ix_vehiculo_chofer_habitual')],
                'constraints': [models.UniqueConstraint(fields=('placa',), name='uq_vehiculo_placa'), models.CheckConstraint(condition=models.Q(('placa', django.db.models.functions.text.Upper('placa'))), name='ck_vehiculo_placa'), models.CheckConstraint(condition=models.Q(('titularidad__in', ['PROPIO', 'ALQUILADO', 'TERCEROS'])), name='ck_vehiculo_titularidad'), models.CheckConstraint(condition=models.Q(('titularidad', 'PROPIO'), ('propietario__isnull', False), _connector='OR'), name='ck_vehiculo_01')],
            },
        ),
        migrations.RunSQL(
            INDICE_BUSQUEDA_DE_ITEMS, reverse_sql="DROP INDEX pedidos.ix_item_catalogo_nombre_trgm;"
        ),
    ]
