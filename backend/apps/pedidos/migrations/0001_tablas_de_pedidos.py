"""Tablas de los pedidos, sus ítems, consultas, lecturas e historiales (D07, RF05 a RF13)."""

import django.db.models.deletion
import django.db.models.functions.comparison
import django.db.models.functions.datetime
import django.db.models.functions.text
import django.db.models.lookups
from django.conf import settings
from django.db import migrations, models


# Copia literal de 04_indices.sql: busca ítems por parte de la descripción, sin mayúsculas ni tildes.
INDICE_BUSQUEDA_DE_ITEMS = """
CREATE INDEX ix_pedido_item_descripcion_trgm ON pedidos.pedido_item
    USING gin (pedidos.normalizar(descripcion) gin_trgm_ops);
"""

# Los historiales son de solo inserción (RNF12). Misma función que protege la auditoría
# (03_funciones_y_disparadores.sql del D07).
PROTEGER_HISTORIALES = """
CREATE OR REPLACE FUNCTION pedidos.rechazar_cambio()
RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN
    RAISE EXCEPTION 'La tabla %.% es de solo inserción: no admite %', TG_TABLE_SCHEMA, TG_TABLE_NAME, TG_OP
        USING ERRCODE = 'insufficient_privilege';
END $$;

CREATE TRIGGER tg_historial_estado_pedido_solo_insercion BEFORE UPDATE OR DELETE ON pedidos.historial_estado_pedido
    FOR EACH ROW EXECUTE FUNCTION pedidos.rechazar_cambio();
CREATE TRIGGER tg_historial_estado_pedido_sin_truncate BEFORE TRUNCATE ON pedidos.historial_estado_pedido
    FOR EACH STATEMENT EXECUTE FUNCTION pedidos.rechazar_cambio();
CREATE TRIGGER tg_historial_estado_item_solo_insercion BEFORE UPDATE OR DELETE ON pedidos.historial_estado_item
    FOR EACH ROW EXECUTE FUNCTION pedidos.rechazar_cambio();
CREATE TRIGGER tg_historial_estado_item_sin_truncate BEFORE TRUNCATE ON pedidos.historial_estado_item
    FOR EACH STATEMENT EXECUTE FUNCTION pedidos.rechazar_cambio();
"""

QUITAR_PROTECCION = """
DROP TRIGGER tg_historial_estado_pedido_solo_insercion ON pedidos.historial_estado_pedido;
DROP TRIGGER tg_historial_estado_pedido_sin_truncate ON pedidos.historial_estado_pedido;
DROP TRIGGER tg_historial_estado_item_solo_insercion ON pedidos.historial_estado_item;
DROP TRIGGER tg_historial_estado_item_sin_truncate ON pedidos.historial_estado_item;
"""

class Migration(migrations.Migration):

    initial = True

    dependencies = [
        ("core", "0002_contador_correlativo"),
        ('catalogos', '0002_valores_iniciales'),
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
    ]

    operations = [
        migrations.CreateModel(
            name='Pedido',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('codigo', models.CharField(max_length=15, verbose_name='Código')),
                ('uuid_cliente', models.UUIDField(verbose_name='Identificador del dispositivo')),
                ('tipo', models.CharField(choices=[('REGULAR', 'Regular'), ('SEMANAL_VIVERES', 'Semanal de víveres'), ('URGENTE', 'Urgente')], max_length=20, verbose_name='Tipo')),
                ('estado', models.CharField(choices=[('ENVIADO', 'Enviado'), ('LEIDO', 'Leído'), ('EN_ATENCION', 'En atención'), ('DESPACHO_PARCIAL', 'Despacho parcial'), ('DESPACHADO', 'Despachado'), ('RECIBIDO_CON_PENDIENTES', 'Recibido con pendientes'), ('CERRADO', 'Cerrado'), ('ANULADO', 'Anulado')], db_default='ENVIADO', default='ENVIADO', max_length=25, verbose_name='Estado')),
                ('fecha_necesaria', models.DateField(verbose_name='Fecha en que se necesita')),
                ('motivo_urgencia', models.CharField(blank=True, max_length=200, null=True, verbose_name='Motivo de la urgencia')),
                ('observacion', models.TextField(blank=True, null=True, verbose_name='Observación')),
                ('canal', models.CharField(choices=[('SISTEMA', 'Sistema'), ('LLAMADA', 'Llamada'), ('MENSAJERIA', 'Mensajería')], db_default='SISTEMA', default='SISTEMA', max_length=12, verbose_name='Canal de origen')),
                ('fecha_hora_dispositivo', models.DateTimeField(verbose_name='Fecha y hora del dispositivo')),
                ('fecha_registro', models.DateTimeField(db_default=django.db.models.functions.datetime.Now(), verbose_name='Fecha de registro')),
                ('fecha_cierre', models.DateTimeField(blank=True, null=True, verbose_name='Fecha de cierre')),
                ('motivo_anulacion', models.TextField(blank=True, null=True, verbose_name='Motivo de anulación')),
                ('fecha_anulacion', models.DateTimeField(blank=True, null=True, verbose_name='Fecha de anulación')),
                ('version', models.IntegerField(db_default=1, default=1, verbose_name='Versión')),
                ('frente_area', models.ForeignKey(blank=True, db_index=False, null=True, on_delete=django.db.models.deletion.PROTECT, related_name='pedidos', to='catalogos.frentearea', verbose_name='Frente o área')),
                ('usuario_anulacion', models.ForeignKey(blank=True, db_index=False, null=True, on_delete=django.db.models.deletion.PROTECT, related_name='+', to=settings.AUTH_USER_MODEL, verbose_name='Anulado por')),
                ('usuario_registro', models.ForeignKey(db_index=False, on_delete=django.db.models.deletion.PROTECT, related_name='+', to=settings.AUTH_USER_MODEL, verbose_name='Registrado por')),
                ('usuario_solicitante', models.ForeignKey(db_index=False, on_delete=django.db.models.deletion.PROTECT, related_name='+', to=settings.AUTH_USER_MODEL, verbose_name='Solicitante')),
            ],
            options={
                'verbose_name': 'Pedido',
                'verbose_name_plural': 'Pedidos',
                'db_table': 'pedido',
                'ordering': ['-fecha_registro', '-id'],
            },
        ),
        migrations.CreateModel(
            name='HistorialEstadoPedido',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('estado_anterior', models.CharField(blank=True, max_length=25, null=True, verbose_name='Estado anterior')),
                ('estado_nuevo', models.CharField(choices=[('ENVIADO', 'Enviado'), ('LEIDO', 'Leído'), ('EN_ATENCION', 'En atención'), ('DESPACHO_PARCIAL', 'Despacho parcial'), ('DESPACHADO', 'Despachado'), ('RECIBIDO_CON_PENDIENTES', 'Recibido con pendientes'), ('CERRADO', 'Cerrado'), ('ANULADO', 'Anulado')], max_length=25, verbose_name='Estado')),
                ('comentario', models.TextField(blank=True, null=True, verbose_name='Comentario')),
                ('fecha_hora', models.DateTimeField(db_default=django.db.models.functions.datetime.Now(), verbose_name='Fecha y hora')),
                ('usuario', models.ForeignKey(blank=True, db_index=False, null=True, on_delete=django.db.models.deletion.PROTECT, related_name='+', to=settings.AUTH_USER_MODEL, verbose_name='Usuario')),
                ('pedido', models.ForeignKey(db_index=False, on_delete=django.db.models.deletion.PROTECT, related_name='historial', to='pedidos.pedido', verbose_name='Pedido')),
            ],
            options={
                'verbose_name': 'Historial de estado del pedido',
                'verbose_name_plural': 'Historial de estados del pedido',
                'db_table': 'historial_estado_pedido',
                'ordering': ['fecha_hora', 'id'],
            },
        ),
        migrations.CreateModel(
            name='PedidoItem',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('tipo_origen', models.CharField(blank=True, choices=[('DIVISION_PARCIAL', 'División parcial'), ('DIVISION_DESPACHO', 'División al despachar'), ('DIVISION_RECEPCION', 'División al recibir'), ('REPOSICION', 'Reposición')], max_length=20, null=True, verbose_name='Tipo de origen')),
                ('descripcion', models.CharField(max_length=200, verbose_name='Descripción')),
                ('cantidad', models.DecimalField(decimal_places=3, max_digits=12, verbose_name='Cantidad')),
                ('finalidad_uso', models.CharField(blank=True, max_length=200, null=True, verbose_name='Para qué')),
                ('foto', models.FileField(blank=True, max_length=255, null=True, upload_to='fotos/items/%Y/%m', verbose_name='Foto')),
                ('marca_preferida', models.CharField(blank=True, max_length=80, null=True, verbose_name='Marca preferida')),
                ('medida_especificacion', models.CharField(blank=True, max_length=80, null=True, verbose_name='Medida o especificación')),
                ('equipo_destino', models.CharField(blank=True, max_length=120, null=True, verbose_name='Equipo de destino')),
                ('reemplaza_malogrado', models.BooleanField(db_default=False, default=False, verbose_name='Reemplaza a uno malogrado')),
                ('perecible', models.BooleanField(db_default=False, default=False, verbose_name='Perecible')),
                ('observacion', models.TextField(blank=True, null=True, verbose_name='Observación')),
                ('estado', models.CharField(choices=[('REGISTRADO', 'Registrado'), ('EN_CONSULTA', 'En consulta'), ('POR_COMPRAR', 'Por comprar'), ('EN_ALMACEN', 'En almacén'), ('POSTERGADO', 'Postergado'), ('DESPACHADO', 'Despachado'), ('RECIBIDO', 'Recibido'), ('RECIBIDO_CON_OBSERVACION', 'Recibido con observación'), ('FALTANTE', 'Faltante'), ('NO_ENVIADO', 'No enviado'), ('ANULADO', 'Anulado')], db_default='REGISTRADO', default='REGISTRADO', max_length=30, verbose_name='Estado')),
                ('descripcion_reemplazo', models.CharField(blank=True, max_length=200, null=True, verbose_name='Sustituto')),
                ('comentario_no_envio', models.TextField(blank=True, null=True, verbose_name='Comentario del no envío')),
                ('motivo_postergacion', models.CharField(blank=True, max_length=200, null=True, verbose_name='Motivo de la postergación')),
                ('fecha_prevista', models.DateField(blank=True, null=True, verbose_name='Fecha prevista')),
                ('fecha_hora_compra', models.DateTimeField(blank=True, null=True, verbose_name='Fecha de la compra')),
                ('proveedor', models.CharField(blank=True, max_length=120, null=True, verbose_name='Proveedor')),
                ('motivo_anulacion', models.TextField(blank=True, null=True, verbose_name='Motivo de anulación')),
                ('fecha_anulacion', models.DateTimeField(blank=True, null=True, verbose_name='Fecha de anulación')),
                ('fecha_registro', models.DateTimeField(db_default=django.db.models.functions.datetime.Now(), verbose_name='Fecha de registro')),
                ('version', models.IntegerField(db_default=1, default=1, verbose_name='Versión')),
                ('categoria_item', models.ForeignKey(blank=True, db_index=False, null=True, on_delete=django.db.models.deletion.PROTECT, related_name='+', to='catalogos.categoriaitem', verbose_name='Categoría')),
                ('item_catalogo', models.ForeignKey(blank=True, db_index=False, null=True, on_delete=django.db.models.deletion.PROTECT, related_name='+', to='catalogos.itemcatalogo', verbose_name='Ítem del catálogo')),
                ('item_origen', models.ForeignKey(blank=True, db_index=False, null=True, on_delete=django.db.models.deletion.PROTECT, related_name='derivados', to='pedidos.pedidoitem', verbose_name='Línea de origen')),
                ('motivo_no_envio', models.ForeignKey(blank=True, db_index=False, null=True, on_delete=django.db.models.deletion.PROTECT, related_name='+', to='catalogos.motivonoenvio', verbose_name='Motivo de no envío')),
                ('pedido', models.ForeignKey(db_index=False, on_delete=django.db.models.deletion.PROTECT, related_name='items', to='pedidos.pedido', verbose_name='Pedido')),
                ('unidad_medida', models.ForeignKey(db_index=False, on_delete=django.db.models.deletion.PROTECT, related_name='+', to='catalogos.unidadmedida', verbose_name='Unidad de medida')),
                ('usuario_anulacion', models.ForeignKey(blank=True, db_index=False, null=True, on_delete=django.db.models.deletion.PROTECT, related_name='+', to=settings.AUTH_USER_MODEL, verbose_name='Anulado por')),
                ('usuario_registro', models.ForeignKey(db_index=False, on_delete=django.db.models.deletion.PROTECT, related_name='+', to=settings.AUTH_USER_MODEL, verbose_name='Registrado por')),
            ],
            options={
                'verbose_name': 'Ítem del pedido',
                'verbose_name_plural': 'Ítems del pedido',
                'db_table': 'pedido_item',
                'ordering': ['id'],
            },
        ),
        migrations.CreateModel(
            name='HistorialEstadoItem',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('estado_anterior', models.CharField(blank=True, max_length=30, null=True, verbose_name='Estado anterior')),
                ('estado_nuevo', models.CharField(choices=[('REGISTRADO', 'Registrado'), ('EN_CONSULTA', 'En consulta'), ('POR_COMPRAR', 'Por comprar'), ('EN_ALMACEN', 'En almacén'), ('POSTERGADO', 'Postergado'), ('DESPACHADO', 'Despachado'), ('RECIBIDO', 'Recibido'), ('RECIBIDO_CON_OBSERVACION', 'Recibido con observación'), ('FALTANTE', 'Faltante'), ('NO_ENVIADO', 'No enviado'), ('ANULADO', 'Anulado')], max_length=30, verbose_name='Estado')),
                ('evento', models.CharField(max_length=40, verbose_name='Evento')),
                ('comentario', models.TextField(blank=True, null=True, verbose_name='Comentario')),
                ('fecha_hora', models.DateTimeField(db_default=django.db.models.functions.datetime.Now(), verbose_name='Fecha y hora')),
                ('despacho_id', models.BigIntegerField(blank=True, null=True, verbose_name='Despacho')),
                ('usuario', models.ForeignKey(blank=True, db_index=False, null=True, on_delete=django.db.models.deletion.PROTECT, related_name='+', to=settings.AUTH_USER_MODEL, verbose_name='Usuario')),
                ('pedido_item', models.ForeignKey(db_index=False, on_delete=django.db.models.deletion.PROTECT, related_name='historial', to='pedidos.pedidoitem', verbose_name='Ítem')),
            ],
            options={
                'verbose_name': 'Historial de estado del ítem',
                'verbose_name_plural': 'Historial de estados del ítem',
                'db_table': 'historial_estado_item',
                'ordering': ['fecha_hora', 'id'],
            },
        ),
        migrations.CreateModel(
            name='ConsultaItem',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('pregunta', models.TextField(verbose_name='Pregunta')),
                ('fecha_pregunta', models.DateTimeField(db_default=django.db.models.functions.datetime.Now(), verbose_name='Fecha de la pregunta')),
                ('respuesta', models.TextField(blank=True, null=True, verbose_name='Respuesta')),
                ('fecha_respuesta', models.DateTimeField(blank=True, null=True, verbose_name='Fecha de la respuesta')),
                ('usuario_pregunta', models.ForeignKey(db_index=False, on_delete=django.db.models.deletion.PROTECT, related_name='+', to=settings.AUTH_USER_MODEL, verbose_name='Preguntó')),
                ('usuario_respuesta', models.ForeignKey(blank=True, db_index=False, null=True, on_delete=django.db.models.deletion.PROTECT, related_name='+', to=settings.AUTH_USER_MODEL, verbose_name='Respondió')),
                ('pedido_item', models.ForeignKey(db_index=False, on_delete=django.db.models.deletion.PROTECT, related_name='consultas', to='pedidos.pedidoitem', verbose_name='Ítem')),
            ],
            options={
                'verbose_name': 'Consulta de un ítem',
                'verbose_name_plural': 'Consultas de ítems',
                'db_table': 'consulta_item',
                'ordering': ['fecha_pregunta', 'id'],
            },
        ),
        migrations.CreateModel(
            name='PedidoLectura',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('fecha_hora', models.DateTimeField(db_default=django.db.models.functions.datetime.Now(), verbose_name='Fecha y hora')),
                ('pedido', models.ForeignKey(db_index=False, on_delete=django.db.models.deletion.PROTECT, related_name='lecturas', to='pedidos.pedido', verbose_name='Pedido')),
                ('usuario', models.ForeignKey(db_index=False, on_delete=django.db.models.deletion.PROTECT, related_name='+', to=settings.AUTH_USER_MODEL, verbose_name='Leído por')),
            ],
            options={
                'verbose_name': 'Lectura de un pedido',
                'verbose_name_plural': 'Lecturas de pedidos',
                'db_table': 'pedido_lectura',
                'ordering': ['fecha_hora', 'id'],
            },
        ),
        migrations.AddIndex(
            model_name='pedido',
            index=models.Index(fields=['frente_area'], name='ix_pedido_frente_area'),
        ),
        migrations.AddIndex(
            model_name='pedido',
            index=models.Index(fields=['usuario_solicitante'], name='ix_pedido_usuario_solicitante'),
        ),
        migrations.AddIndex(
            model_name='pedido',
            index=models.Index(fields=['usuario_registro'], name='ix_pedido_usuario_registro'),
        ),
        migrations.AddIndex(
            model_name='pedido',
            index=models.Index(fields=['usuario_anulacion'], name='ix_pedido_usuario_anulacion'),
        ),
        migrations.AddIndex(
            model_name='pedido',
            index=models.Index(fields=['estado', '-fecha_registro'], name='ix_pedido_estado_fecha'),
        ),
        migrations.AddIndex(
            model_name='pedido',
            index=models.Index(fields=['fecha_necesaria'], name='ix_pedido_fecha_necesaria'),
        ),
        migrations.AddConstraint(
            model_name='pedido',
            constraint=models.UniqueConstraint(fields=('codigo',), name='uq_pedido_codigo'),
        ),
        migrations.AddConstraint(
            model_name='pedido',
            constraint=models.UniqueConstraint(fields=('uuid_cliente',), name='uq_pedido_uuid_cliente'),
        ),
        migrations.AddConstraint(
            model_name='pedido',
            constraint=models.CheckConstraint(condition=models.Q(('codigo__regex', '^PED-[0-9]{4}-[0-9]{5}$')), name='ck_pedido_codigo'),
        ),
        migrations.AddConstraint(
            model_name='pedido',
            constraint=models.CheckConstraint(condition=models.Q(('tipo__in', ['REGULAR', 'SEMANAL_VIVERES', 'URGENTE'])), name='ck_pedido_tipo'),
        ),
        migrations.AddConstraint(
            model_name='pedido',
            constraint=models.CheckConstraint(condition=models.Q(('estado__in', ['ENVIADO', 'LEIDO', 'EN_ATENCION', 'DESPACHO_PARCIAL', 'DESPACHADO', 'RECIBIDO_CON_PENDIENTES', 'CERRADO', 'ANULADO'])), name='ck_pedido_estado'),
        ),
        migrations.AddConstraint(
            model_name='pedido',
            constraint=models.CheckConstraint(condition=models.Q(('canal__in', ['SISTEMA', 'LLAMADA', 'MENSAJERIA'])), name='ck_pedido_canal'),
        ),
        migrations.AddConstraint(
            model_name='pedido',
            constraint=models.CheckConstraint(condition=models.Q(('version__gt', 0)), name='ck_pedido_version'),
        ),
        migrations.AddConstraint(
            model_name='pedido',
            constraint=models.CheckConstraint(condition=models.Q(models.Q(('tipo', 'URGENTE'), _negated=True), ('motivo_urgencia__isnull', False), _connector='OR'), name='ck_pedido_01'),
        ),
        migrations.AddConstraint(
            model_name='pedido',
            constraint=models.CheckConstraint(condition=models.Q(('fecha_necesaria__gte', django.db.models.functions.comparison.Cast(models.Func(models.F('fecha_hora_dispositivo'), output_field=models.DateTimeField(), template="%(expressions)s AT TIME ZONE 'America/Lima'"), output_field=models.DateField()))), name='ck_pedido_02'),
        ),
        migrations.AddConstraint(
            model_name='pedido',
            constraint=models.CheckConstraint(condition=models.Q(('fecha_anulacion__isnull', True), models.Q(('motivo_anulacion__isnull', False), ('usuario_anulacion__isnull', False)), _connector='OR'), name='ck_pedido_03'),
        ),
        migrations.AddConstraint(
            model_name='pedido',
            constraint=models.CheckConstraint(condition=models.Q(('canal', 'SISTEMA'), models.Q(('usuario_registro', models.F('usuario_solicitante')), _negated=True), _connector='OR'), name='ck_pedido_04'),
        ),
        migrations.AddIndex(
            model_name='historialestadopedido',
            index=models.Index(fields=['pedido'], name='ix_historial_estado_pedido_pedido'),
        ),
        migrations.AddIndex(
            model_name='historialestadopedido',
            index=models.Index(fields=['usuario'], name='ix_historial_estado_pedido_usuario'),
        ),
        migrations.AddIndex(
            model_name='historialestadopedido',
            index=models.Index(fields=['pedido', 'fecha_hora'], name='ix_historial_pedido_fecha'),
        ),
        migrations.AddConstraint(
            model_name='historialestadopedido',
            constraint=models.CheckConstraint(condition=models.Q(('estado_nuevo__in', ['ENVIADO', 'LEIDO', 'EN_ATENCION', 'DESPACHO_PARCIAL', 'DESPACHADO', 'RECIBIDO_CON_PENDIENTES', 'CERRADO', 'ANULADO'])), name='ck_historial_estado_pedido_estado_nuevo'),
        ),
        migrations.AddIndex(
            model_name='pedidoitem',
            index=models.Index(fields=['pedido'], name='ix_pedido_item_pedido'),
        ),
        migrations.AddIndex(
            model_name='pedidoitem',
            index=models.Index(fields=['item_origen'], name='ix_pedido_item_item_origen'),
        ),
        migrations.AddIndex(
            model_name='pedidoitem',
            index=models.Index(fields=['unidad_medida'], name='ix_pedido_item_unidad_medida'),
        ),
        migrations.AddIndex(
            model_name='pedidoitem',
            index=models.Index(fields=['categoria_item'], name='ix_pedido_item_categoria_item'),
        ),
        migrations.AddIndex(
            model_name='pedidoitem',
            index=models.Index(fields=['item_catalogo'], name='ix_pedido_item_item_catalogo'),
        ),
        migrations.AddIndex(
            model_name='pedidoitem',
            index=models.Index(fields=['motivo_no_envio'], name='ix_pedido_item_motivo_no_envio'),
        ),
        migrations.AddIndex(
            model_name='pedidoitem',
            index=models.Index(fields=['usuario_anulacion'], name='ix_pedido_item_usuario_anulacion'),
        ),
        migrations.AddIndex(
            model_name='pedidoitem',
            index=models.Index(fields=['usuario_registro'], name='ix_pedido_item_usuario_registro'),
        ),
        migrations.AddIndex(
            model_name='pedidoitem',
            index=models.Index(fields=['estado'], name='ix_pedido_item_estado'),
        ),
        migrations.AddIndex(
            model_name='pedidoitem',
            index=models.Index(condition=models.Q(('estado', 'POSTERGADO')), fields=['fecha_prevista'], name='ix_pedido_item_postergado'),
        ),
        migrations.AddConstraint(
            model_name='pedidoitem',
            constraint=models.CheckConstraint(condition=models.Q(('tipo_origen__in', ['DIVISION_PARCIAL', 'DIVISION_DESPACHO', 'DIVISION_RECEPCION', 'REPOSICION'])), name='ck_pedido_item_tipo_origen'),
        ),
        migrations.AddConstraint(
            model_name='pedidoitem',
            constraint=models.CheckConstraint(condition=models.Q(('cantidad__gt', 0)), name='ck_pedido_item_cantidad'),
        ),
        migrations.AddConstraint(
            model_name='pedidoitem',
            constraint=models.CheckConstraint(condition=models.Q(('estado__in', ['REGISTRADO', 'EN_CONSULTA', 'POR_COMPRAR', 'EN_ALMACEN', 'POSTERGADO', 'DESPACHADO', 'RECIBIDO', 'RECIBIDO_CON_OBSERVACION', 'FALTANTE', 'NO_ENVIADO', 'ANULADO'])), name='ck_pedido_item_estado'),
        ),
        migrations.AddConstraint(
            model_name='pedidoitem',
            constraint=models.CheckConstraint(condition=models.Q(('version__gt', 0)), name='ck_pedido_item_version'),
        ),
        migrations.AddConstraint(
            model_name='pedidoitem',
            constraint=models.CheckConstraint(condition=models.Q(models.Q(('item_origen__isnull', True), ('tipo_origen__isnull', True)), models.Q(('item_origen__isnull', False), ('tipo_origen__isnull', False)), _connector='OR'), name='ck_pedido_item_01'),
        ),
        migrations.AddConstraint(
            model_name='pedidoitem',
            constraint=models.CheckConstraint(condition=models.Q(models.Q(('estado', 'NO_ENVIADO'), _negated=True), ('motivo_no_envio__isnull', False), _connector='OR'), name='ck_pedido_item_02'),
        ),
        migrations.AddConstraint(
            model_name='pedidoitem',
            constraint=models.CheckConstraint(condition=models.Q(models.Q(('estado', 'POSTERGADO'), _negated=True), models.Q(('fecha_prevista__isnull', False), ('motivo_postergacion__isnull', False)), _connector='OR'), name='ck_pedido_item_03'),
        ),
        migrations.AddConstraint(
            model_name='pedidoitem',
            constraint=models.CheckConstraint(condition=models.Q(models.Q(('estado', 'ANULADO'), _negated=True), models.Q(('fecha_anulacion__isnull', False), ('motivo_anulacion__isnull', False), ('usuario_anulacion__isnull', False)), _connector='OR'), name='ck_pedido_item_04'),
        ),
        migrations.AddConstraint(
            model_name='pedidoitem',
            constraint=models.CheckConstraint(condition=models.Q(('descripcion_reemplazo__isnull', True), models.Q(('estado__in', ['REGISTRADO', 'EN_CONSULTA']), _negated=True), _connector='OR'), name='ck_pedido_item_05'),
        ),
        migrations.AddConstraint(
            model_name='pedidoitem',
            constraint=models.CheckConstraint(condition=models.Q(('item_origen__isnull', True), models.Q(('item_origen', models.F('id')), _negated=True), _connector='OR'), name='ck_pedido_item_06'),
        ),
        migrations.AddIndex(
            model_name='historialestadoitem',
            index=models.Index(fields=['pedido_item'], name='ix_historial_estado_item_pedido_item'),
        ),
        migrations.AddIndex(
            model_name='historialestadoitem',
            index=models.Index(fields=['usuario'], name='ix_historial_estado_item_usuario'),
        ),
        migrations.AddIndex(
            model_name='historialestadoitem',
            index=models.Index(fields=['despacho_id'], name='ix_historial_estado_item_despacho'),
        ),
        migrations.AddIndex(
            model_name='historialestadoitem',
            index=models.Index(fields=['pedido_item', 'fecha_hora'], name='ix_historial_item_fecha'),
        ),
        migrations.AddConstraint(
            model_name='historialestadoitem',
            constraint=models.CheckConstraint(condition=models.Q(('estado_nuevo__in', ['REGISTRADO', 'EN_CONSULTA', 'POR_COMPRAR', 'EN_ALMACEN', 'POSTERGADO', 'DESPACHADO', 'RECIBIDO', 'RECIBIDO_CON_OBSERVACION', 'FALTANTE', 'NO_ENVIADO', 'ANULADO'])), name='ck_historial_estado_item_estado_nuevo'),
        ),
        migrations.AddIndex(
            model_name='consultaitem',
            index=models.Index(fields=['pedido_item'], name='ix_consulta_item_pedido_item'),
        ),
        migrations.AddIndex(
            model_name='consultaitem',
            index=models.Index(fields=['usuario_pregunta'], name='ix_consulta_item_usuario_pregunta'),
        ),
        migrations.AddIndex(
            model_name='consultaitem',
            index=models.Index(fields=['usuario_respuesta'], name='ix_consulta_item_usuario_respuesta'),
        ),
        migrations.AddConstraint(
            model_name='consultaitem',
            constraint=models.CheckConstraint(condition=models.Q(models.Q(('fecha_respuesta__isnull', True), ('respuesta__isnull', True), ('usuario_respuesta__isnull', True)), models.Q(('fecha_respuesta__isnull', False), ('respuesta__isnull', False), ('usuario_respuesta__isnull', False)), _connector='OR'), name='ck_consulta_item_01'),
        ),
        migrations.AddConstraint(
            model_name='consultaitem',
            constraint=models.CheckConstraint(condition=models.Q(('respuesta__isnull', True), django.db.models.lookups.GreaterThan(django.db.models.functions.text.Length(django.db.models.functions.text.Trim('respuesta')), 0), _connector='OR'), name='ck_consulta_item_02'),
        ),
        migrations.AddConstraint(
            model_name='consultaitem',
            constraint=models.UniqueConstraint(condition=models.Q(('respuesta__isnull', True)), fields=('pedido_item',), name='ux_consulta_abierta'),
        ),
        migrations.AddIndex(
            model_name='pedidolectura',
            index=models.Index(fields=['usuario'], name='ix_pedido_lectura_usuario'),
        ),
        migrations.AddConstraint(
            model_name='pedidolectura',
            constraint=models.UniqueConstraint(fields=('pedido', 'usuario'), name='uq_pedido_lectura_pedido_usuario'),
        ),
        migrations.RunSQL(
            INDICE_BUSQUEDA_DE_ITEMS,
            reverse_sql="DROP INDEX pedidos.ix_pedido_item_descripcion_trgm;",
        ),
        migrations.RunSQL(PROTEGER_HISTORIALES, reverse_sql=QUITAR_PROTECCION),
    ]
