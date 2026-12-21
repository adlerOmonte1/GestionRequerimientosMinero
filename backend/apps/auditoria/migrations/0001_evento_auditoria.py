"""Tabla de la auditoría y su protección de solo inserción (D07, RF44, RNF12, CU-09.1).

El permiso quita UPDATE, DELETE y TRUNCATE a `pedidos_app` (scripts/dev/aplicar_permisos.sh); los
disparadores rechazan el cambio aunque lo intente el dueño del esquema.
"""

import django.db.models.deletion
import django.db.models.functions.datetime
from django.conf import settings
from django.db import migrations, models


# Copia literal de 03_funciones_y_disparadores.sql del D07. Los historiales de los módulos 4 y 7
# reutilizan la función.
PROTEGER_DE_CAMBIOS = """
CREATE OR REPLACE FUNCTION pedidos.rechazar_cambio()
RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN
    RAISE EXCEPTION 'La tabla %.% es de solo inserción: no admite %', TG_TABLE_SCHEMA, TG_TABLE_NAME, TG_OP
        USING ERRCODE = 'insufficient_privilege';
END $$;

CREATE TRIGGER tg_evento_auditoria_solo_insercion BEFORE UPDATE OR DELETE ON pedidos.evento_auditoria
    FOR EACH ROW EXECUTE FUNCTION pedidos.rechazar_cambio();
CREATE TRIGGER tg_evento_auditoria_sin_truncate BEFORE TRUNCATE ON pedidos.evento_auditoria
    FOR EACH STATEMENT EXECUTE FUNCTION pedidos.rechazar_cambio();
"""

QUITAR_PROTECCION = """
DROP TRIGGER tg_evento_auditoria_solo_insercion ON pedidos.evento_auditoria;
DROP TRIGGER tg_evento_auditoria_sin_truncate ON pedidos.evento_auditoria;
DROP FUNCTION pedidos.rechazar_cambio();
"""


class Migration(migrations.Migration):

    initial = True

    dependencies = [
        ("core", "0001_esquema"),
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
    ]

    operations = [
        migrations.CreateModel(
            name='EventoAuditoria',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('fecha_hora', models.DateTimeField(db_default=django.db.models.functions.datetime.Now(), verbose_name='Fecha y hora')),
                ('accion', models.CharField(choices=[('CREAR', 'Creación'), ('MODIFICAR', 'Cambio'), ('CAMBIAR_ESTADO', 'Cambio de estado'), ('ANULAR', 'Anulación'), ('DESACTIVAR', 'Desactivación'), ('INICIAR_SESION', 'Inicio de sesión'), ('SESION_FALLIDA', 'Inicio de sesión fallido')], max_length=20, verbose_name='Acción')),
                ('entidad', models.CharField(max_length=60, verbose_name='Entidad')),
                ('entidad_id', models.BigIntegerField(verbose_name='Identificador del registro')),
                ('codigo_entidad', models.CharField(blank=True, max_length=20, null=True, verbose_name='Código')),
                ('valores_anteriores', models.JSONField(blank=True, null=True, verbose_name='Valores anteriores')),
                ('valores_nuevos', models.JSONField(blank=True, null=True, verbose_name='Valores nuevos')),
                ('motivo', models.TextField(blank=True, null=True, verbose_name='Motivo')),
                ('direccion_ip', models.GenericIPAddressField(blank=True, null=True, verbose_name='Dirección IP')),
                ('usuario', models.ForeignKey(blank=True, db_index=False, null=True, on_delete=django.db.models.deletion.PROTECT, related_name='+', to=settings.AUTH_USER_MODEL, verbose_name='Usuario')),
            ],
            options={
                'verbose_name': 'Evento de auditoría',
                'verbose_name_plural': 'Eventos de auditoría',
                'db_table': 'evento_auditoria',
                'ordering': ['-fecha_hora', '-id'],
                'indexes': [models.Index(fields=['usuario'], name='ix_evento_auditoria_usuario'), models.Index(fields=['entidad', 'entidad_id'], name='ix_auditoria_entidad'), models.Index(fields=['usuario', '-fecha_hora'], name='ix_auditoria_usuario_fecha'), models.Index(fields=['-fecha_hora'], name='ix_auditoria_fecha'), models.Index(condition=models.Q(('codigo_entidad__isnull', False)), fields=['codigo_entidad'], name='ix_auditoria_codigo')],
                'constraints': [models.CheckConstraint(condition=models.Q(('accion__in', ['CREAR', 'MODIFICAR', 'CAMBIAR_ESTADO', 'ANULAR', 'DESACTIVAR', 'INICIAR_SESION', 'SESION_FALLIDA'])), name='ck_evento_auditoria_accion')],
            },
        ),
        migrations.RunSQL(PROTEGER_DE_CAMBIOS, reverse_sql=QUITAR_PROTECCION),
    ]
