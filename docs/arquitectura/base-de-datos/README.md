# Base de datos

- Documento completo: [D07 Diseño de la base de datos](../../expediente/D07-diseno-base-datos.md).
- Scripts SQL de referencia (PostgreSQL 16, esquema `pedidos`): [scripts-sql/](scripts-sql). Se ejecutan en orden 00 a 07; `instalar.sh` arma una base de prueba desde cero y `resultado_pruebas_16-12-2026.txt` es la salida de las pruebas P01 a P23.
- En el sistema, las tablas se crean con migraciones de Django que deben coincidir con `02_tablas.sql` (HT02). El script `01_tablas_publicas_desarrollo.sql` simula las tablas `usuario` y `rol` de la tesis y es solo para desarrollo.

## Decisiones de datos (D06 §9)

El modelo de datos detallado se definió en el modelo de datos del proyecto y se implementa en la historia técnica HT02. Esta vista resume las decisiones que afectan a la arquitectura.

| **Aspecto**                 | **Decisión**                                                                                                                                                                                                                                            |
|-----------------------------|---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| Esquema                     | Todas las tablas nuevas van en el esquema «pedidos»; Django usa search_path=pedidos,public.                                                                                                                                                             |
| Compatibilidad con la tesis | public.usuario y public.rol se leen con modelos managed=False; el perfil del sistema se guarda en pedidos.usuario_perfil.                                                                                                                               |
| Tablas principales          | pedido, pedido_item, pedido_lectura, asignacion_item, despacho, despacho_detalle, equipo, orden_mantenimiento, taller_externo, vehiculo, chofer, categoria_item, item_catalogo, notificacion, suscripcion_push, evento_auditoria, contador_correlativo. |
| Códigos                     | PED-, DES- y MAN-AAAA-NNNNN con reinicio anual; el contador se bloquea con SELECT FOR UPDATE dentro de la transacción.                                                                                                                                  |
| Idempotencia                | pedido.uuid_cliente con restricción única; se guardan fecha_hora_cliente y fecha_registro por separado.                                                                                                                                                 |
| Concurrencia                | Campo version en pedido, pedido_item, despacho y orden_mantenimiento; la actualización compara la versión enviada.                                                                                                                                      |
| Bajas                       | Baja lógica (activo = falso o estado ANULADO); no se borran registros con historia.                                                                                                                                                                     |
| Auditoría                   | evento_auditoria solo de inserción; el usuario de base de datos de la aplicación no tiene permisos UPDATE ni DELETE sobre ella.                                                                                                                         |
| Convenciones                | Nombres en español, snake_case, claves primarias bigint y fechas timestamptz.                                                                                                                                                                           |


