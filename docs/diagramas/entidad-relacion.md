# Diagrama entidad-relación del sistema

> Generado por `scripts/docs/generar_er.py` desde `docs/arquitectura/base-de-datos/scripts-sql/` (01_tablas_publicas_desarrollo.sql, 02_tablas.sql). No se edita a mano: se cambia el SQL o las migraciones y se vuelve a generar.

Es el único diagrama de clases de datos del sistema: 30 tablas y 58 llaves foráneas. Las tablas `usuario` y `rol` son de la base de la tesis (esquema `public`, solo lectura); el resto está en el esquema `pedidos`. Las clases del código (modelos de Django) deben coincidir con este diagrama; las demás clases (servicios, vistas) pueden cambiar sin tocarlo.

Notación: `||` uno obligatorio, `|o` cero o uno, `o{` cero o muchos. La etiqueta de cada relación es la columna FK.

| Grupo | Tablas |
|---|---|
| Cuentas (tesis) y perfiles | `usuario`, `rol`, `usuario_perfil`, `suscripcion_push` |
| Catálogos | `unidad_medida`, `categoria_item`, `item_catalogo`, `motivo_no_envio`, `frente_area`, `tipo_equipo`, `tipo_vehiculo`, `taller_externo`, `parametro_sistema`, `chofer`, `vehiculo` |
| Pedidos y atención | `pedido`, `pedido_lectura`, `historial_estado_pedido`, `pedido_item`, `consulta_item`, `asignacion_item`, `historial_estado_item` |
| Despachos y recepción | `despacho`, `despacho_detalle` |
| Mantenimiento | `equipo`, `orden_mantenimiento`, `historial_estado_orden` |
| Transversales | `evento_auditoria`, `notificacion`, `contador_correlativo` |

```mermaid
erDiagram
    rol {
        bigint id PK
        varchar nombre UK
    }
    usuario {
        bigint id PK
        varchar nombre_usuario UK
        varchar correo UK
        varchar nombres
        varchar apellidos
        varchar clave
        boolean activo
        bigint rol_id FK
    }
    usuario_perfil {
        bigint id PK
        bigint usuario_id FK, UK
        varchar perfil
        varchar cargo
        boolean activo
        timestamptz fecha_creacion
        timestamptz fecha_actualizacion
    }
    suscripcion_push {
        bigint id PK
        bigint usuario_id FK
        text endpoint UK
        varchar clave_p256dh
        varchar clave_auth
        varchar agente_usuario
        boolean activo
        timestamptz fecha_creacion
        timestamptz fecha_ultimo_envio
    }
    unidad_medida {
        bigint id PK
        varchar nombre
        varchar grupo
        smallint orden
        boolean activo
        timestamptz fecha_creacion
    }
    categoria_item {
        bigint id PK
        varchar nombre
        boolean activo
        timestamptz fecha_creacion
    }
    item_catalogo {
        bigint id PK
        varchar nombre
        bigint unidad_medida_id FK
        bigint categoria_item_id FK
        bigint usuario_creacion_id FK
        boolean activo
        timestamptz fecha_creacion
    }
    motivo_no_envio {
        bigint id PK
        varchar nombre
        smallint orden
        boolean activo
        timestamptz fecha_creacion
    }
    frente_area {
        bigint id PK
        varchar nombre
        boolean activo
        timestamptz fecha_creacion
    }
    tipo_equipo {
        bigint id PK
        varchar nombre
        boolean activo
        timestamptz fecha_creacion
    }
    tipo_vehiculo {
        bigint id PK
        varchar nombre
        varchar clase
        boolean activo
        timestamptz fecha_creacion
    }
    taller_externo {
        bigint id PK
        varchar nombre
        varchar telefono
        varchar direccion
        boolean activo
        timestamptz fecha_creacion
    }
    parametro_sistema {
        bigint id PK
        varchar clave UK
        varchar valor
        varchar tipo_dato
        varchar descripcion
        timestamptz fecha_actualizacion
        bigint usuario_actualizacion_id FK
    }
    chofer {
        bigint id PK
        varchar nombres
        varchar apellidos
        char dni
        varchar telefono
        boolean activo
        timestamptz fecha_creacion
    }
    vehiculo {
        bigint id PK
        varchar placa UK
        bigint tipo_vehiculo_id FK
        varchar titularidad
        varchar propietario
        bigint chofer_habitual_id FK
        varchar observacion
        boolean activo
        timestamptz fecha_creacion
        timestamptz fecha_actualizacion
    }
    pedido {
        bigint id PK
        varchar codigo UK
        uuid uuid_cliente UK
        varchar tipo
        varchar estado
        date fecha_necesaria
        bigint frente_area_id FK
        varchar motivo_urgencia
        text observacion
        varchar canal
        timestamptz fecha_hora_dispositivo
        timestamptz fecha_registro
        timestamptz fecha_cierre
        text motivo_anulacion
        timestamptz fecha_anulacion
        bigint usuario_solicitante_id FK
        bigint usuario_registro_id FK
        bigint usuario_anulacion_id FK
        integer version
    }
    pedido_lectura {
        bigint id PK
        bigint pedido_id FK
        bigint usuario_id FK
        timestamptz fecha_hora
    }
    historial_estado_pedido {
        bigint id PK
        bigint pedido_id FK
        varchar estado_anterior
        varchar estado_nuevo
        text comentario
        timestamptz fecha_hora
        bigint usuario_id FK
    }
    pedido_item {
        bigint id PK
        bigint pedido_id FK
        bigint item_origen_id FK
        varchar tipo_origen
        varchar descripcion
        numeric cantidad
        bigint unidad_medida_id FK
        bigint categoria_item_id FK
        bigint item_catalogo_id FK
        varchar finalidad_uso
        varchar foto
        varchar marca_preferida
        varchar medida_especificacion
        varchar equipo_destino
        boolean reemplaza_malogrado
        boolean perecible
        text observacion
        varchar estado
        varchar descripcion_reemplazo
        bigint motivo_no_envio_id FK
        text comentario_no_envio
        varchar motivo_postergacion
        date fecha_prevista
        timestamptz fecha_hora_compra
        varchar proveedor
        numeric monto_compra
        text motivo_anulacion
        timestamptz fecha_anulacion
        bigint usuario_anulacion_id FK
        timestamptz fecha_registro
        bigint usuario_registro_id FK
        integer version
    }
    consulta_item {
        bigint id PK
        bigint pedido_item_id FK
        text pregunta
        bigint usuario_pregunta_id FK
        timestamptz fecha_pregunta
        text respuesta
        bigint usuario_respuesta_id FK
        timestamptz fecha_respuesta
    }
    asignacion_item {
        bigint id PK
        bigint pedido_item_id FK
        bigint usuario_asignado_id FK
        bigint usuario_asigna_id FK
        timestamptz fecha_asignacion
        timestamptz fecha_retiro
        bigint usuario_retiro_id FK
    }
    historial_estado_item {
        bigint id PK
        bigint pedido_item_id FK
        varchar estado_anterior
        varchar estado_nuevo
        varchar evento
        text comentario
        timestamptz fecha_hora
        bigint usuario_id FK
        bigint despacho_id FK
    }
    despacho {
        bigint id PK
        varchar codigo UK
        varchar sentido
        varchar estado
        bigint vehiculo_id FK
        bigint chofer_id FK
        timestamptz fecha_hora_salida
        timestamptz fecha_hora_llegada
        smallint numero_bultos
        text observacion
        varchar motivo_sin_carga
        text motivo_anulacion
        timestamptz fecha_anulacion
        bigint usuario_anulacion_id FK
        timestamptz fecha_registro
        bigint usuario_registro_id FK
        integer version
    }
    despacho_detalle {
        bigint id PK
        bigint despacho_id FK
        bigint pedido_item_id FK
        bigint orden_mantenimiento_id FK
        numeric cantidad_enviada
        numeric cantidad_recibida
        varchar estado_recepcion
        text comentario_recepcion
        timestamptz fecha_recepcion
        bigint usuario_recepcion_id FK
    }
    equipo {
        bigint id PK
        bigint tipo_equipo_id FK
        varchar marca
        varchar modelo
        varchar codigo_interno
        varchar numero_serie
        timestamptz fecha_baja
        text motivo_baja
        boolean activo
        timestamptz fecha_creacion
        bigint usuario_creacion_id FK
    }
    orden_mantenimiento {
        bigint id PK
        varchar codigo UK
        bigint equipo_id FK
        varchar estado
        text falla_observada
        varchar posible_causa
        date fecha_falla
        boolean detiene_operacion
        varchar foto
        bigint taller_externo_id FK
        text comentario_recojo
        timestamptz fecha_reporte
        timestamptz fecha_cierre
        bigint usuario_reporta_id FK
        integer version
    }
    historial_estado_orden {
        bigint id PK
        bigint orden_mantenimiento_id FK
        varchar estado_anterior
        varchar estado_nuevo
        varchar evento
        text comentario
        timestamptz fecha_hora
        bigint usuario_id FK
        bigint usuario_responsable_id FK
        varchar responsable_tercero
        bigint despacho_id FK
        bigint taller_externo_id FK
    }
    evento_auditoria {
        bigint id PK
        timestamptz fecha_hora
        bigint usuario_id FK
        varchar accion
        varchar entidad
        bigint entidad_id
        varchar codigo_entidad
        jsonb valores_anteriores
        jsonb valores_nuevos
        text motivo
        inet direccion_ip
    }
    notificacion {
        bigint id PK
        bigint usuario_destino_id FK
        varchar tipo
        varchar titulo
        varchar mensaje
        varchar enlace
        bigint pedido_id FK
        bigint despacho_id FK
        bigint orden_mantenimiento_id FK
        timestamptz fecha_creacion
        timestamptz fecha_lectura
        varchar estado_envio
        smallint intentos
        timestamptz fecha_envio
    }
    contador_correlativo {
        bigint id PK
        varchar prefijo
        smallint anio
        integer ultimo_valor
    }
    rol |o--o{ usuario : "rol_id"
    usuario ||--|o usuario_perfil : "usuario_id"
    usuario ||--o{ suscripcion_push : "usuario_id"
    unidad_medida |o--o{ item_catalogo : "unidad_medida_id"
    categoria_item |o--o{ item_catalogo : "categoria_item_id"
    usuario |o--o{ item_catalogo : "usuario_creacion_id"
    usuario |o--o{ parametro_sistema : "usuario_actualizacion_id"
    tipo_vehiculo ||--o{ vehiculo : "tipo_vehiculo_id"
    chofer ||--o{ vehiculo : "chofer_habitual_id"
    frente_area |o--o{ pedido : "frente_area_id"
    usuario ||--o{ pedido : "usuario_solicitante_id"
    usuario ||--o{ pedido : "usuario_registro_id"
    usuario |o--o{ pedido : "usuario_anulacion_id"
    pedido ||--o{ pedido_lectura : "pedido_id"
    usuario ||--o{ pedido_lectura : "usuario_id"
    pedido ||--o{ historial_estado_pedido : "pedido_id"
    usuario |o--o{ historial_estado_pedido : "usuario_id"
    pedido ||--o{ pedido_item : "pedido_id"
    pedido_item |o--o{ pedido_item : "item_origen_id"
    unidad_medida ||--o{ pedido_item : "unidad_medida_id"
    categoria_item |o--o{ pedido_item : "categoria_item_id"
    item_catalogo |o--o{ pedido_item : "item_catalogo_id"
    motivo_no_envio |o--o{ pedido_item : "motivo_no_envio_id"
    usuario |o--o{ pedido_item : "usuario_anulacion_id"
    usuario ||--o{ pedido_item : "usuario_registro_id"
    pedido_item ||--o{ consulta_item : "pedido_item_id"
    usuario ||--o{ consulta_item : "usuario_pregunta_id"
    usuario |o--o{ consulta_item : "usuario_respuesta_id"
    pedido_item ||--o{ asignacion_item : "pedido_item_id"
    usuario ||--o{ asignacion_item : "usuario_asignado_id"
    usuario ||--o{ asignacion_item : "usuario_asigna_id"
    usuario |o--o{ asignacion_item : "usuario_retiro_id"
    pedido_item ||--o{ historial_estado_item : "pedido_item_id"
    usuario |o--o{ historial_estado_item : "usuario_id"
    despacho |o--o{ historial_estado_item : "despacho_id"
    vehiculo ||--o{ despacho : "vehiculo_id"
    chofer ||--o{ despacho : "chofer_id"
    usuario |o--o{ despacho : "usuario_anulacion_id"
    usuario ||--o{ despacho : "usuario_registro_id"
    despacho ||--o{ despacho_detalle : "despacho_id"
    pedido_item |o--o{ despacho_detalle : "pedido_item_id"
    orden_mantenimiento |o--o{ despacho_detalle : "orden_mantenimiento_id"
    usuario |o--o{ despacho_detalle : "usuario_recepcion_id"
    tipo_equipo ||--o{ equipo : "tipo_equipo_id"
    usuario ||--o{ equipo : "usuario_creacion_id"
    equipo ||--o{ orden_mantenimiento : "equipo_id"
    taller_externo |o--o{ orden_mantenimiento : "taller_externo_id"
    usuario ||--o{ orden_mantenimiento : "usuario_reporta_id"
    orden_mantenimiento ||--o{ historial_estado_orden : "orden_mantenimiento_id"
    usuario ||--o{ historial_estado_orden : "usuario_id"
    usuario |o--o{ historial_estado_orden : "usuario_responsable_id"
    despacho |o--o{ historial_estado_orden : "despacho_id"
    taller_externo |o--o{ historial_estado_orden : "taller_externo_id"
    usuario |o--o{ evento_auditoria : "usuario_id"
    usuario ||--o{ notificacion : "usuario_destino_id"
    pedido |o--o{ notificacion : "pedido_id"
    despacho |o--o{ notificacion : "despacho_id"
    orden_mantenimiento |o--o{ notificacion : "orden_mantenimiento_id"
```

Fuente del detalle de cada columna: [D07 Diseño de la base de datos](../expediente/D07-diseno-base-datos.md).
