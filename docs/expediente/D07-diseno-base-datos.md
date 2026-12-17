# D07 – Diseño de la base de datos

> **Aviso (17/12/2026).** Este documento es la copia del expediente firmado y no se edita. Hay decisiones posteriores que mandan sobre él (sistema independiente con usuarios propios y sin correo, RF22 retirado, vehículos en catálogos, decisiones del §13, §15, §17 y §11 cerradas). Detalle por documento en [pendientes](../pendientes.md#documentos-del-expediente-que-necesitan-una-versión-nueva); se consolidarán en una versión nueva.

> Fuente: versión final del expediente técnico (DOCX del 16/12/2026), convertida a Markdown sin cambiar el contenido. Las imágenes están en `img/D07/`. Si este texto y el DOCX difieren, manda el DOCX.

## 1. DATOS GENERALES DEL DOCUMENTO

| **Nombre del proyecto**      | Sistema web de gestión de requerimientos y despachos entre la unidad minera y la oficina administrativa                                                    |
|------------------------------|------------------------------------------------------------------------------------------------------------------------------------------------------------|
| **Documento**                | Diseño de la base de datos (modelo entidad-relación, diccionario de datos, normalización y scripts SQL)                                                    |
| **Empresa**                  | Construcción y Minería E.I.R.L.TDEA – CONSMIN E.I.R.L.TDEA                                                                                                 |
| **Patrocinador**             | Gerencia General – Rubén Omonte Veramendi                                                                                                                  |
| **Responsable del proyecto** | Adler Clin Omonte Sánchez                                                                                                                                  |
| **Fase del proyecto**        | Diseño (30/11/2026 – 16/12/2026)                                                                                                                           |
| **Fecha de emisión**         | Miércoles 16 de diciembre de 2026                                                                                                                          |
| **Documentos de referencia** | D03 – Especificación de requerimientos de software; D04 – Product backlog e historias de usuario; D06 – Documento de arquitectura (ADR-04, ADR-07, ADR-08) |
| **Motor de base de datos**   | PostgreSQL 16 · esquema propio «pedidos» · zona horaria America/Lima                                                                                       |
| **Herramientas**             | Notación pata de gallo (crow's foot), draw.io (fuentes .drawio), exportación PNG, scripts SQL probados en PostgreSQL 16.15, Word y PDF                     |
| **Código del documento**     | D07 – Diseño de la base de datos · Versión 1.0                                                                                                             |

### 1.1. Control de versiones

| **Versión** | **Fecha**  | **Autor**            | **Descripción**                                                                                                                                                                                                                  |
|-------------|------------|----------------------|----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| 1.0         | 16/12/2026 | Adler Omonte Sánchez | Versión inicial: modelo conceptual y entidad-relación de 28 tablas, diccionario de datos, reglas de integridad, normalización a 3FN, índices, funciones, vistas, permisos, 8 scripts SQL y resultados de 23 pruebas automáticas. |

## 2. INTRODUCCIÓN

### 2.1. Propósito

El presente documento corresponde al entregable D07 del proyecto. Define cómo se guardan los datos del sistema de pedidos y despachos entre la unidad minera y la oficina administrativa de CONSMIN: qué tablas existen, qué guarda cada columna, cómo se relacionan, qué reglas protege la propia base de datos y con qué scripts se crea. Desarrolla la vista de datos del documento de arquitectura (D06, sección 9) y es la base para las migraciones de Django de la historia técnica HT02 del D04.

### 2.2. Alcance

Cubre la base de datos de la versión 1.0 del sistema: el esquema propio «pedidos» con 28 tablas, 4 vistas y 3 funciones, y la forma en que este esquema usa las tablas usuario y rol de la base de la tesis LogisticaMinera, que no se modifican. Se incluyen el modelo conceptual, el modelo entidad-relación por módulos, el diccionario de datos, las reglas de integridad, la normalización, los índices, los permisos, los scripts de creación y el resultado de las pruebas hechas sobre esos scripts.

Quedan fuera de alcance el pesaje, la tara y los ingresos de mineral (RNF18), el inventario de almacén y el costo de las reparaciones de equipos, que el D03 deja fuera de la versión 1.0.

### 2.3. Referencias

- D03 – Especificación de requerimientos de software, versión 1.0: estados de ítem, pedido, despacho y orden (sección 8), datos de cada entidad (sección 9), RF01–RF54, RNF01–RNF22 y reglas RN01–RN26.
- D04 – Product backlog e historias de usuario, versión final: HU01–HU10 y historias técnicas HT01–HT03, en especial HT02 «Crear el esquema inicial de la base de datos».
- D06 – Documento de arquitectura del sistema, versión 1.0: ADR-04 (PostgreSQL con esquema propio), ADR-07 (códigos correlativos) y ADR-08 (auditoría de solo inserción).
- Documentos de trabajo del proyecto: modelo de datos de pedidos v0.1 y análisis de estados y campos rev. 2.
- PostgreSQL Global Development Group. PostgreSQL 16 Documentation. https://www.postgresql.org/docs/16/
- Codd, E. F. (1972). Further Normalization of the Data Base Relational Model; Elmasri, R. y Navathe, S. Fundamentos de sistemas de bases de datos (normalización 1FN a 3FN).
- Ley N.º 29733, Ley de Protección de Datos Personales (Perú), y su reglamento.

### 2.4. Convenciones

- Nombres en español, en minúsculas y con guion bajo (snake_case), en singular para las tablas, como pide el RNF17 para seguir las convenciones del sistema de ingresos de mineral de la empresa.
- Toda tabla tiene una clave primaria «id» de tipo bigint generada por identidad. Las claves foráneas se llaman como la tabla referida más «\_id» (por ejemplo, pedido_id); cuando una tabla se refiere dos veces a la misma tabla, el nombre indica el papel (usuario_registro_id, usuario_anulacion_id).
- Las restricciones tienen nombre: pk\_ (clave primaria), fk\_ (clave foránea), uq\_ (único), ck\_ (verificación), ux\_ (índice único) e ix\_ (índice).
- Fechas con hora en timestamptz (se guardan en UTC y se muestran en hora de Lima); fechas sin hora en date. Cantidades en numeric(12,3), que admite decimales; montos en numeric(12,2).
- Los estados se guardan como texto en mayúsculas (por ejemplo, EN_ALMACEN), con una restricción CHECK que solo admite los valores del D03.
- En los diagramas se usa la notación pata de gallo: \|\| uno y solo uno, o\| cero o uno, o\< cero o muchos. Las columnas en negrita son obligatorias (NOT NULL).
- Cada decisión que no consta en los documentos D03, D04 o D06 se marca como «Propuesta – pendiente de confirmar por el usuario», con la alternativa evaluada.

## 3. FUENTES Y CRITERIOS DE DISEÑO

### 3.1. De dónde sale cada parte del modelo

| **Parte del modelo**             | **Fuente**                                                                                                                                                     |
|----------------------------------|----------------------------------------------------------------------------------------------------------------------------------------------------------------|
| Entidades y sus datos            | D03 sección 9 (9.1 pedido, 9.2 ítem, 9.3 atención, 9.4 despacho, 9.5 vehículo y conductor, 9.6 recepción, 9.7 orden de mantenimiento, 9.8 catálogos iniciales) |
| Estados y transiciones           | D03 sección 8 (8.1 ítem, 8.2 orden de mantenimiento, 8.3 estado calculado del pedido, 8.4 despacho)                                                            |
| Reglas que protege la base       | D03 RN05–RN26 (decisiones por ítem, divisiones, reposiciones, baja lógica, concurrencia, una orden abierta por equipo)                                         |
| Códigos, baja lógica y auditoría | D03 RN18, RN19, RNF12, RNF17; D04 HT02 CA1–CA4; D06 ADR-07 y ADR-08                                                                                            |
| Motor, esquema y usuarios        | D06 ADR-04: PostgreSQL 16, esquema «pedidos», tablas usuario y rol de la tesis sin modificar                                                                   |
| Notificaciones                   | D03 RF41–RF43; D06 ADR-06 (Web Push con bandeja interna)                                                                                                       |
| Pedidos sin conexión             | D03 RF08, RNF06; D06 ADR-05 (identificador generado en el dispositivo)                                                                                         |

### 3.2. Criterios de diseño

- **La base de datos protege las reglas que no deben romperse aunque falle el código**: formatos de código, valores de estado, datos obligatorios según el estado, cantidades positivas, una sola orden abierta por equipo y auditoría que no se puede modificar. Las reglas que dependen de quién hace la operación o de una secuencia de pasos (por ejemplo, qué perfil puede anular) se validan en la capa de servicios de Django (D06, ADR-02) y se prueban en el D08.
- **Ningún registro se borra** (RN19): las tablas maestras tienen la columna «activo» y las operaciones tienen anulación con motivo, fecha y usuario. El usuario de la aplicación no tiene permiso DELETE.
- **Cada cambio de estado deja rastro** en una tabla de historial (pedido, ítem y orden) y cada operación en la auditoría, ambas de solo inserción.
- **Un dato se guarda en un solo lugar** (tercera forma normal). Lo que se puede calcular, como la ubicación de un equipo o la clase de un vehículo, se obtiene con una vista; las dos excepciones se justifican en la sección 8.4.
- **El modelo encaja con la arquitectura del D06**: Django crea las tablas con migraciones a partir de este diseño; las tablas de la tesis se leen como modelos no administrados (managed = False); la zona horaria es America/Lima y los códigos se reinician el 1 de enero según la hora de Lima.

### 3.3. Ajustes respecto del modelo de trabajo v0.1

El modelo de datos de trabajo (v0.1) se revisó contra la versión final del D03 y del D04. Los cambios fueron los siguientes:

| **N.º** | **Cambio**                                                                                            | **Motivo**                                                                                                                                                              |
|---------|-------------------------------------------------------------------------------------------------------|-------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| 1       | Se quitó la columna «decisión» del ítem.                                                              | La decisión (comprar, almacén, postergar, no enviar) ya queda en el estado del ítem y en el evento de su historial; guardarla aparte podía contradecir al estado (3FN). |
| 2       | La marca Reemplazo es la columna descripcion_reemplazo.                                               | Según RN07, el reemplazo acompaña a la decisión de compra o almacén y solo necesita saber qué se enviará en su lugar.                                                   |
| 3       | La clase del vehículo se guarda en el tipo de vehículo.                                               | D03 §9.5 dice que la clase (menor o mayor) depende del tipo; guardarla en cada vehículo sería una dependencia transitiva.                                               |
| 4       | La ubicación del equipo se calcula con la vista v_equipo_ubicacion.                                   | La ubicación depende del estado de su orden abierta (RF40); guardarla repetiría información.                                                                            |
| 5       | La sede del usuario no se guarda.                                                                     | Se deduce del perfil: el Personal de Unidad Minera está en la mina y el Personal de Oficina en la oficina (D03 sección 4).                                              |
| 6       | Se agregaron pedido_lectura, asignacion_item, consulta_item, suscripcion_push y contador_correlativo. | Para guardar quién leyó (RF15), quién es responsable (RF17), las consultas (RF12), las suscripciones push (RF41) y los correlativos por año (HT02).                     |
| 7       | Se agregó la columna version a pedido, pedido_item, despacho y orden_mantenimiento.                   | Bloqueo optimista para RN22: si dos usuarios modifican lo mismo a la vez, la segunda operación se rechaza.                                                              |

## 4. MODELO CONCEPTUAL DE DATOS

El modelo se organiza en seis módulos. La tabla 1 resume las tablas de cada módulo y la figura 1 muestra cómo se relacionan entre sí.

| **Módulo**     | **Tablas**                                                                                                                                    | **Qué guarda**                                                                                                                                          |
|----------------|-----------------------------------------------------------------------------------------------------------------------------------------------|---------------------------------------------------------------------------------------------------------------------------------------------------------|
| Seguridad      | usuario_perfil, suscripcion_push (2)                                                                                                          | Perfil de cada usuario en este sistema y suscripciones a notificaciones push.                                                                           |
| Catálogos      | unidad_medida, categoria_item, item_catalogo, motivo_no_envio, frente_area, tipo_equipo, tipo_vehiculo, taller_externo, parametro_sistema (9) | Listas que administra el Administrador: unidades, categorías, ítems frecuentes, motivos, frentes, tipos de equipo y de vehículo, talleres y parámetros. |
| Pedidos        | pedido, pedido_lectura, historial_estado_pedido, pedido_item, consulta_item, asignacion_item, historial_estado_item (7)                       | Pedidos de la unidad minera, sus ítems, la atención de cada ítem (consultas, responsables, decisiones) y su línea de tiempo.                            |
| Despachos      | chofer, vehiculo, despacho, despacho_detalle (4)                                                                                              | Vehículos, conductores, despachos y la carga de cada despacho con su recepción.                                                                         |
| Mantenimiento  | equipo, orden_mantenimiento, historial_estado_orden (3)                                                                                       | Equipos, órdenes de mantenimiento y la línea de tiempo de cada orden.                                                                                   |
| Transversales  | evento_auditoria, notificacion, contador_correlativo (3)                                                                                      | Auditoría, notificaciones y contadores de códigos que usan todos los módulos.                                                                           |
| Tesis (public) | usuario, rol (2)                                                                                                                              | Usuarios y roles de la base de la tesis LogisticaMinera. Se leen y no se modifican en su estructura (D06, ADR-04).                                      |

*Tabla 1. Módulos y tablas del esquema «pedidos». Fuente: elaboración propia.*

### 4.1. Relaciones principales

- Un **pedido** tiene uno o muchos **ítems**; cada ítem pertenece a un solo pedido. Un ítem puede originar otros ítems por división o reposición (relación del ítem consigo mismo, RN06, RN12, RN23, RN24).
- Un ítem puede tener muchas **consultas**, muchas **asignaciones** de responsable y muchos registros en su **historial**.
- Un **despacho** tiene muchas filas de **carga** (despacho_detalle); cada fila lleva exactamente un ítem o un equipo (por su orden de mantenimiento) y guarda su recepción.
- Un despacho usa un **vehículo** y un **conductor**; cada vehículo tiene un tipo, del que sale su clase, y un conductor habitual.
- Un **equipo** puede tener muchas **órdenes de mantenimiento** en el tiempo, pero solo una abierta a la vez (RN26). Cada orden tiene su historial de estados, con el taller y el despacho de cada etapa.
- Un **usuario** de la tesis tiene un **perfil** en este sistema y aparece como autor en las operaciones (quién registra, anula, recibe o responde).

![Figura 1. Modelo entidad-relación general del esquema «pedidos»](img/D07/figura-01-modelo-entidad-relacion-general-del-esquema-pedidos.png)

Figura 1. Modelo entidad-relación general del esquema «pedidos»

*Fuente: elaboración propia – F01-er-general.drawio*

*Vista general con los nombres de las tablas. Las relaciones con usuario y las de notificación se detallan en las figuras 2 a 6.*

## 5. MODELO ENTIDAD-RELACIÓN POR MÓDULOS

Las figuras 2 a 6 muestran cada módulo con sus columnas. Las tablas de otros módulos aparecen solo con las columnas necesarias para entender la relación. Los archivos .drawio pueden abrirse y editarse en draw.io (app.diagrams.net).

![Figura 2. Pedido, lectura e historial de estados](img/D07/figura-02-pedido-lectura-e-historial-de-estados.png)

Figura 2. Pedido, lectura e historial de estados

*Fuente: elaboración propia – F02-er-pedido.drawio*

*El estado del pedido se calcula desde sus ítems (D03 §8.3) con la función calcular_estado_pedido y se guarda para filtrar las bandejas.*

![Figura 3. Ítem del pedido y su atención](img/D07/figura-03-item-del-pedido-y-su-atencion.png)

Figura 3. Ítem del pedido y su atención

*Fuente: elaboración propia – F03-er-item-atencion.drawio*

*item_origen_id liga las líneas que nacen de una división o reposición con el ítem original; tipo_origen dice cuál fue el caso.*

![Figura 4. Despachos, carga, vehículos y conductores](img/D07/figura-04-despachos-carga-vehiculos-y-conductores.png)

Figura 4. Despachos, carga, vehículos y conductores

*Fuente: elaboración propia – F04-er-despachos.drawio*

*Cada fila de despacho_detalle lleva un ítem o un equipo, nunca ambos; la recepción se registra por fila (RF29).*

![Figura 5. Equipos y órdenes de mantenimiento](img/D07/figura-05-equipos-y-ordenes-de-mantenimiento.png)

Figura 5. Equipos y órdenes de mantenimiento

*Fuente: elaboración propia – F05-er-mantenimiento.drawio*

*El historial de la orden guarda el responsable, el taller y el despacho de cada etapa, de donde salen los tiempos (RF39).*

![Figura 6. Seguridad, auditoría, notificaciones y parámetros](img/D07/figura-06-seguridad-auditoria-notificaciones-y-parametros.png)

Figura 6. Seguridad, auditoría, notificaciones y parámetros

*Fuente: elaboración propia – F06-er-seguridad-transversales.drawio*

*usuario y rol son tablas de la tesis (esquema public); este sistema solo agrega usuario_perfil.*

## 6. DICCIONARIO DE DATOS

Para cada tabla se indican su propósito, el requerimiento que la origina y sus columnas. La columna «Nulo» indica si el dato es opcional. En «Reglas» se resumen la clave primaria (PK), las claves foráneas (FK), la unicidad, los valores permitidos y el valor por defecto. Las reglas que combinan varias columnas están en la sección 7.

### 6.1. pedidos.usuario_perfil

Perfil de cada usuario en este sistema (RF02, RF03). Separa los datos propios del sistema de la tabla usuario de la tesis. *Origen: D03 RF02, RF03; D04 HT01.*

| **Columna**         | **Tipo**    | **Nulo** | **Reglas**                                     | **Descripción**                                                               |
|---------------------|-------------|----------|------------------------------------------------|-------------------------------------------------------------------------------|
| id                  | bigint      | No       | PK, identidad                                  | Identificador interno (clave primaria).                                       |
| usuario_id          | bigint      | No       | FK → public.usuario; Único                     | Usuario de la tesis al que pertenece el perfil (uno a uno).                   |
| perfil              | varchar(20) | No       | Valores: UNIDAD_MINERA, OFICINA, ADMINISTRADOR | Personal de Unidad Minera, Personal de Oficina o Administrador (RF02).        |
| cargo               | varchar(80) | Sí       | —                                              | Cargo o función (por ejemplo, encargado de cocina).                           |
| activo              | boolean     | No       | Por defecto: verdadero                         | Baja lógica: FALSE oculta el registro en los formularios sin borrarlo (RN19). |
| fecha_creacion      | timestamptz | No       | Por defecto: fecha y hora actual               | Fecha y hora de registro (servidor).                                          |
| fecha_actualizacion | timestamptz | Sí       | —                                              | Última modificación.                                                          |

### 6.2. pedidos.suscripcion_push

Suscripciones Web Push de cada navegador del usuario (RF41, ADR-06). *Origen: D03 RF41; D06 ADR-06; modelo-datos-pedidos.md.*

| **Columna**        | **Tipo**     | **Nulo** | **Reglas**                       | **Descripción**                                                               |
|--------------------|--------------|----------|----------------------------------|-------------------------------------------------------------------------------|
| id                 | bigint       | No       | PK, identidad                    | Identificador interno (clave primaria).                                       |
| usuario_id         | bigint       | No       | FK → public.usuario              | Usuario dueño de la suscripción.                                              |
| endpoint           | text         | No       | Único                            | Dirección del servicio push del navegador.                                    |
| clave_p256dh       | varchar(200) | No       | —                                | Clave pública del navegador para cifrar el mensaje.                           |
| clave_auth         | varchar(100) | No       | —                                | Secreto de autenticación del navegador.                                       |
| agente_usuario     | varchar(300) | Sí       | —                                | Navegador y sistema operativo, para soporte.                                  |
| activo             | boolean      | No       | Por defecto: verdadero           | Baja lógica: FALSE oculta el registro en los formularios sin borrarlo (RN19). |
| fecha_creacion     | timestamptz  | No       | Por defecto: fecha y hora actual | Fecha y hora de registro (servidor).                                          |
| fecha_ultimo_envio | timestamptz  | Sí       | —                                | Último envío exitoso.                                                         |

### 6.3. pedidos.unidad_medida

Catálogo de unidades de medida (RF48, D03 §9.8). *Origen: D03 RF48, §9.8.*

| **Columna**    | **Tipo**    | **Nulo** | **Reglas**                                                   | **Descripción**                                                               |
|----------------|-------------|----------|--------------------------------------------------------------|-------------------------------------------------------------------------------|
| id             | bigint      | No       | PK, identidad                                                | Identificador interno (clave primaria).                                       |
| nombre         | varchar(40) | No       | Único sin distinguir mayúsculas, tildes ni espacios          | Nombre de la unidad (unidad, caja, kilogramo…).                               |
| grupo          | varchar(20) | No       | Valores: CONTEO, EMPAQUE, PESO, VOLUMEN, LONGITUD_SUPERFICIE | Grupo de D03 §9.8: conteo, empaque, peso, volumen, longitud y superficie.     |
| orden          | smallint    | No       | Por defecto: 0                                               | Orden de presentación en las listas.                                          |
| activo         | boolean     | No       | Por defecto: verdadero                                       | Baja lógica: FALSE oculta el registro en los formularios sin borrarlo (RN19). |
| fecha_creacion | timestamptz | No       | Por defecto: fecha y hora actual                             | Fecha y hora de registro (servidor).                                          |

### 6.4. pedidos.categoria_item

Categorías opcionales de los ítems (RF48, D03 §9.8). *Origen: D03 RF48, §9.8.*

| **Columna**    | **Tipo**    | **Nulo** | **Reglas**                                          | **Descripción**                                                               |
|----------------|-------------|----------|-----------------------------------------------------|-------------------------------------------------------------------------------|
| id             | bigint      | No       | PK, identidad                                       | Identificador interno (clave primaria).                                       |
| nombre         | varchar(80) | No       | Único sin distinguir mayúsculas, tildes ni espacios | Nombre de la categoría.                                                       |
| activo         | boolean     | No       | Por defecto: verdadero                              | Baja lógica: FALSE oculta el registro en los formularios sin borrarlo (RN19). |
| fecha_creacion | timestamptz | No       | Por defecto: fecha y hora actual                    | Fecha y hora de registro (servidor).                                          |

### 6.5. pedidos.item_catalogo

Descripciones de ítems que se sugieren al escribir (RF07) y que crecen con el uso (RF49). *Origen: D03 RF07, RF49; D04 HT01 CA5.1–CA5.3.*

| **Columna**         | **Tipo**     | **Nulo** | **Reglas**                                          | **Descripción**                                                               |
|---------------------|--------------|----------|-----------------------------------------------------|-------------------------------------------------------------------------------|
| id                  | bigint       | No       | PK, identidad                                       | Identificador interno (clave primaria).                                       |
| nombre              | varchar(200) | No       | Único sin distinguir mayúsculas, tildes ni espacios | Descripción normalizada del ítem.                                             |
| unidad_medida_id    | bigint       | Sí       | FK → unidad_medida                                  | Unidad sugerida (la última usada).                                            |
| categoria_item_id   | bigint       | Sí       | FK → categoria_item                                 | Categoría sugerida.                                                           |
| usuario_creacion_id | bigint       | Sí       | FK → public.usuario                                 | Usuario cuya descripción originó la entrada.                                  |
| activo              | boolean      | No       | Por defecto: verdadero                              | Baja lógica: FALSE oculta el registro en los formularios sin borrarlo (RN19). |
| fecha_creacion      | timestamptz  | No       | Por defecto: fecha y hora actual                    | Fecha y hora de registro (servidor).                                          |

### 6.6. pedidos.motivo_no_envio

Motivos para la decisión No enviar (RN09, D03 §9.8). *Origen: D03 RN09, RF20, §9.8.*

| **Columna**    | **Tipo**    | **Nulo** | **Reglas**                                          | **Descripción**                                                               |
|----------------|-------------|----------|-----------------------------------------------------|-------------------------------------------------------------------------------|
| id             | bigint      | No       | PK, identidad                                       | Identificador interno (clave primaria).                                       |
| nombre         | varchar(80) | No       | Único sin distinguir mayúsculas, tildes ni espacios | Motivo.                                                                       |
| orden          | smallint    | No       | Por defecto: 0                                      | Orden en la lista.                                                            |
| activo         | boolean     | No       | Por defecto: verdadero                              | Baja lógica: FALSE oculta el registro en los formularios sin borrarlo (RN19). |
| fecha_creacion | timestamptz | No       | Por defecto: fecha y hora actual                    | Fecha y hora de registro (servidor).                                          |

### 6.7. pedidos.frente_area

Frentes o áreas de la unidad minera que originan pedidos (RF48). *Origen: D03 RF05, RF48, §9.1.*

| **Columna**    | **Tipo**    | **Nulo** | **Reglas**                                          | **Descripción**                                                               |
|----------------|-------------|----------|-----------------------------------------------------|-------------------------------------------------------------------------------|
| id             | bigint      | No       | PK, identidad                                       | Identificador interno (clave primaria).                                       |
| nombre         | varchar(80) | No       | Único sin distinguir mayúsculas, tildes ni espacios | Nombre del frente o área.                                                     |
| activo         | boolean     | No       | Por defecto: verdadero                              | Baja lógica: FALSE oculta el registro en los formularios sin borrarlo (RN19). |
| fecha_creacion | timestamptz | No       | Por defecto: fecha y hora actual                    | Fecha y hora de registro (servidor).                                          |

### 6.8. pedidos.tipo_equipo

Tipos de equipo para mantenimiento (RF48, D03 §9.8). *Origen: D03 RF33, RF48, §9.8.*

| **Columna**    | **Tipo**    | **Nulo** | **Reglas**                                          | **Descripción**                                                               |
|----------------|-------------|----------|-----------------------------------------------------|-------------------------------------------------------------------------------|
| id             | bigint      | No       | PK, identidad                                       | Identificador interno (clave primaria).                                       |
| nombre         | varchar(60) | No       | Único sin distinguir mayúsculas, tildes ni espacios | Tipo (bomba, compresora, motor…).                                             |
| activo         | boolean     | No       | Por defecto: verdadero                              | Baja lógica: FALSE oculta el registro en los formularios sin borrarlo (RN19). |
| fecha_creacion | timestamptz | No       | Por defecto: fecha y hora actual                    | Fecha y hora de registro (servidor).                                          |

### 6.9. pedidos.tipo_vehiculo

Tipos de vehículo con su clase (RF48, D03 §9.5 y §9.8). *Origen: D03 RF27, RF48, §9.5, §9.8.*

| **Columna**    | **Tipo**    | **Nulo** | **Reglas**                                          | **Descripción**                                                               |
|----------------|-------------|----------|-----------------------------------------------------|-------------------------------------------------------------------------------|
| id             | bigint      | No       | PK, identidad                                       | Identificador interno (clave primaria).                                       |
| nombre         | varchar(60) | No       | Único sin distinguir mayúsculas, tildes ni espacios | Tipo (camioneta, volquete, camión, otro).                                     |
| clase          | varchar(10) | No       | Valores: MENOR, MAYOR                               | Clase que se asigna automáticamente al vehículo según su tipo (D03 §9.5).     |
| activo         | boolean     | No       | Por defecto: verdadero                              | Baja lógica: FALSE oculta el registro en los formularios sin borrarlo (RN19). |
| fecha_creacion | timestamptz | No       | Por defecto: fecha y hora actual                    | Fecha y hora de registro (servidor).                                          |

### 6.10. pedidos.taller_externo

Talleres a los que se llevan los equipos (RF37). *Origen: D03 RF37, RF48.*

| **Columna**    | **Tipo**     | **Nulo** | **Reglas**                                          | **Descripción**                                                               |
|----------------|--------------|----------|-----------------------------------------------------|-------------------------------------------------------------------------------|
| id             | bigint       | No       | PK, identidad                                       | Identificador interno (clave primaria).                                       |
| nombre         | varchar(120) | No       | Único sin distinguir mayúsculas, tildes ni espacios | Nombre del taller.                                                            |
| telefono       | varchar(20)  | Sí       | —                                                   | Teléfono de contacto.                                                         |
| direccion      | varchar(200) | Sí       | —                                                   | Dirección (opcional).                                                         |
| activo         | boolean      | No       | Por defecto: verdadero                              | Baja lógica: FALSE oculta el registro en los formularios sin borrarlo (RN19). |
| fecha_creacion | timestamptz  | No       | Por defecto: fecha y hora actual                    | Fecha y hora de registro (servidor).                                          |

### 6.11. pedidos.parametro_sistema

Parámetros de operación configurables por el Administrador (RF50). *Origen: D03 RF43, RF50; D04 HT01 CA6.*

| **Columna**              | **Tipo**     | **Nulo** | **Reglas**                                | **Descripción**                          |
|--------------------------|--------------|----------|-------------------------------------------|------------------------------------------|
| id                       | bigint       | No       | PK, identidad                             | Identificador interno (clave primaria).  |
| clave                    | varchar(60)  | No       | Único                                     | Nombre técnico del parámetro.            |
| valor                    | varchar(200) | No       | —                                         | Valor vigente, guardado como texto.      |
| tipo_dato                | varchar(10)  | No       | Valores: ENTERO, DECIMAL, TEXTO, BOOLEANO | Tipo para validar el valor (HT01 CA6.2). |
| descripcion              | varchar(250) | No       | —                                         | Qué controla el parámetro.               |
| fecha_actualizacion      | timestamptz  | No       | Por defecto: fecha y hora actual          | Última modificación.                     |
| usuario_actualizacion_id | bigint       | Sí       | FK → public.usuario                       | Último usuario que lo modificó.          |

### 6.12. pedidos.chofer

Conductores de los vehículos (D03 §9.5). Se mantiene el nombre de tabla del D06; en pantalla se muestra «conductor». *Origen: D03 RF27, §9.5, RNF13.*

| **Columna**    | **Tipo**    | **Nulo** | **Reglas**                       | **Descripción**                                                               |
|----------------|-------------|----------|----------------------------------|-------------------------------------------------------------------------------|
| id             | bigint      | No       | PK, identidad                    | Identificador interno (clave primaria).                                       |
| nombres        | varchar(80) | No       | —                                | Nombres.                                                                      |
| apellidos      | varchar(80) | No       | —                                | Apellidos.                                                                    |
| dni            | char(8)     | Sí       | 8 dígitos                        | DNI (opcional, dato personal protegido, RNF13).                               |
| telefono       | varchar(15) | Sí       | —                                | Teléfono (opcional, dato personal protegido, RNF13).                          |
| activo         | boolean     | No       | Por defecto: verdadero           | Baja lógica: FALSE oculta el registro en los formularios sin borrarlo (RN19). |
| fecha_creacion | timestamptz | No       | Por defecto: fecha y hora actual | Fecha y hora de registro (servidor).                                          |

### 6.13. pedidos.vehiculo

Vehículos que trasladan la carga, con su conductor habitual (RF27). *Origen: D03 RF27, RF28, §9.5.*

| **Columna**         | **Tipo**     | **Nulo** | **Reglas**                           | **Descripción**                                                               |
|---------------------|--------------|----------|--------------------------------------|-------------------------------------------------------------------------------|
| id                  | bigint       | No       | PK, identidad                        | Identificador interno (clave primaria).                                       |
| placa               | varchar(10)  | No       | Único; En mayúsculas                 | Placa, única y en mayúsculas.                                                 |
| tipo_vehiculo_id    | bigint       | No       | FK → tipo_vehiculo                   | Tipo del vehículo; de él sale la clase.                                       |
| titularidad         | varchar(10)  | No       | Valores: PROPIO, ALQUILADO, TERCEROS | Propio, alquilado o de terceros.                                              |
| propietario         | varchar(120) | Sí       | —                                    | Propietario o empresa; obligatorio si no es propio.                           |
| chofer_habitual_id  | bigint       | No       | FK → chofer                          | Conductor que se propone al elegir el vehículo.                               |
| observacion         | varchar(250) | Sí       | —                                    | Marca, color, capacidad, etc.                                                 |
| activo              | boolean      | No       | Por defecto: verdadero               | Baja lógica: FALSE oculta el registro en los formularios sin borrarlo (RN19). |
| fecha_creacion      | timestamptz  | No       | Por defecto: fecha y hora actual     | Fecha y hora de registro (servidor).                                          |
| fecha_actualizacion | timestamptz  | Sí       | —                                    | Última modificación.                                                          |

### 6.14. pedidos.pedido

Cabecera del pedido de la unidad minera (RF05, RF09). El estado se calcula desde sus ítems (RF23, D03 §8.3). *Origen: D03 RF05, RF08, RF09, RF11, RF23, §8.3, §9.1.*

| **Columna**            | **Tipo**     | **Nulo** | **Reglas**                                                                                                                          | **Descripción**                                                                         |
|------------------------|--------------|----------|-------------------------------------------------------------------------------------------------------------------------------------|-----------------------------------------------------------------------------------------|
| id                     | bigint       | No       | PK, identidad                                                                                                                       | Identificador interno (clave primaria).                                                 |
| codigo                 | varchar(15)  | No       | Único; Formato PED-AAAA-NNNNN                                                                                                       | Código PED-AAAA-NNNNN (HT02).                                                           |
| uuid_cliente           | uuid         | No       | Único                                                                                                                               | Identificador generado en el dispositivo; evita duplicados al reintentar (RF08, RNF06). |
| tipo                   | varchar(20)  | No       | Valores: REGULAR, SEMANAL_VIVERES, URGENTE                                                                                          | Regular, semanal de víveres o urgente.                                                  |
| estado                 | varchar(25)  | No       | Valores: ENVIADO, LEIDO, EN_ATENCION, DESPACHO_PARCIAL, DESPACHADO, RECIBIDO_CON_PENDIENTES, CERRADO, ANULADO; Por defecto: ENVIADO | Estado calculado (D03 §8.3); se guarda para consultar y filtrar.                        |
| fecha_necesaria        | date         | No       | —                                                                                                                                   | Fecha en que se necesita; no anterior al día de creación.                               |
| frente_area_id         | bigint       | Sí       | FK → frente_area                                                                                                                    | Frente o área (opcional).                                                               |
| motivo_urgencia        | varchar(200) | Sí       | —                                                                                                                                   | Obligatorio si el pedido es urgente.                                                    |
| observacion            | text         | Sí       | —                                                                                                                                   | Observación general.                                                                    |
| canal                  | varchar(12)  | No       | Valores: SISTEMA, LLAMADA, MENSAJERIA; Por defecto: SISTEMA                                                                         | Canal de origen (RF09).                                                                 |
| fecha_hora_dispositivo | timestamptz  | No       | —                                                                                                                                   | Fecha y hora de creación según el dispositivo (D03 §9.1).                               |
| fecha_registro         | timestamptz  | No       | Por defecto: fecha y hora actual                                                                                                    | Fecha y hora en que el servidor recibió el pedido.                                      |
| fecha_cierre           | timestamptz  | Sí       | —                                                                                                                                   | Cuándo pasó a CERRADO.                                                                  |
| motivo_anulacion       | text         | Sí       | —                                                                                                                                   | Motivo de la anulación del pedido completo (RN11).                                      |
| fecha_anulacion        | timestamptz  | Sí       | —                                                                                                                                   | Fecha y hora de anulación.                                                              |
| usuario_solicitante_id | bigint       | No       | FK → public.usuario                                                                                                                 | Solicitante (usuario de la unidad minera).                                              |
| usuario_registro_id    | bigint       | No       | FK → public.usuario                                                                                                                 | Quien registró el pedido (el solicitante o la oficina, RN20).                           |
| usuario_anulacion_id   | bigint       | Sí       | FK → public.usuario                                                                                                                 | Quien anuló el pedido.                                                                  |
| version                | integer      | No       | Mayor que cero; Por defecto: 1                                                                                                      | Bloqueo optimista (RN22): se incrementa en cada actualización.                          |

### 6.15. pedidos.pedido_lectura

Lectura de cada pedido por el personal de oficina: quién y cuándo (RF15). *Origen: D03 RF15, RN20.*

| **Columna** | **Tipo**    | **Nulo** | **Reglas**                       | **Descripción**                         |
|-------------|-------------|----------|----------------------------------|-----------------------------------------|
| id          | bigint      | No       | PK, identidad                    | Identificador interno (clave primaria). |
| pedido_id   | bigint      | No       | FK → pedido                      | Pedido leído.                           |
| usuario_id  | bigint      | No       | FK → public.usuario              | Usuario de oficina que lo leyó.         |
| fecha_hora  | timestamptz | No       | Por defecto: fecha y hora actual | Primera lectura de ese usuario.         |

### 6.16. pedidos.historial_estado_pedido

Cambios del estado calculado del pedido, para su línea de tiempo y los tiempos de lectura y atención (RF45, RF51). Tabla de solo inserción: no admite cambios ni borrado. *Origen: D03 RF45, RF51.*

| **Columna**     | **Tipo**    | **Nulo** | **Reglas**                                                                                                    | **Descripción**                                                 |
|-----------------|-------------|----------|---------------------------------------------------------------------------------------------------------------|-----------------------------------------------------------------|
| id              | bigint      | No       | PK, identidad                                                                                                 | Identificador interno (clave primaria).                         |
| pedido_id       | bigint      | No       | FK → pedido                                                                                                   | Pedido.                                                         |
| estado_anterior | varchar(25) | Sí       | —                                                                                                             | Estado previo (nulo al crearse).                                |
| estado_nuevo    | varchar(25) | No       | Valores: ENVIADO, LEIDO, EN_ATENCION, DESPACHO_PARCIAL, DESPACHADO, RECIBIDO_CON_PENDIENTES, CERRADO, ANULADO | Estado resultante.                                              |
| comentario      | text        | Sí       | —                                                                                                             | Motivo, si lo hubo.                                             |
| fecha_hora      | timestamptz | No       | Por defecto: fecha y hora actual                                                                              | Momento del cambio.                                             |
| usuario_id      | bigint      | Sí       | FK → public.usuario                                                                                           | Usuario cuya acción originó el cambio (nulo si fue el sistema). |

### 6.17. pedidos.pedido_item

Ítem (línea) de un pedido con su atención (RF06, RF16–RF22). Las divisiones y reposiciones se ligan al ítem de origen. *Origen: D03 RF06, RF10, RF16–RF22, RN06–RN12, RN23–RN25, §8.1, §9.2, §9.3.*

| **Columna**           | **Tipo**      | **Nulo** | **Reglas**                                                                                                                                                                    | **Descripción**                                                                                 |
|-----------------------|---------------|----------|-------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|-------------------------------------------------------------------------------------------------|
| id                    | bigint        | No       | PK, identidad                                                                                                                                                                 | Identificador interno (clave primaria).                                                         |
| pedido_id             | bigint        | No       | FK → pedido                                                                                                                                                                   | Pedido al que pertenece.                                                                        |
| item_origen_id        | bigint        | Sí       | FK → pedido_item                                                                                                                                                              | Ítem del que proviene por división o reposición (RN06, RN12, RN23, RN24).                       |
| tipo_origen           | varchar(20)   | Sí       | Valores: DIVISION_PARCIAL, DIVISION_DESPACHO, DIVISION_RECEPCION, REPOSICION                                                                                                  | Cómo se originó la línea derivada.                                                              |
| descripcion           | varchar(200)  | No       | —                                                                                                                                                                             | Descripción del ítem.                                                                           |
| cantidad              | numeric(12,3) | No       | Mayor que cero                                                                                                                                                                | Cantidad pedida o de la línea; mayor que cero, admite decimales.                                |
| unidad_medida_id      | bigint        | No       | FK → unidad_medida                                                                                                                                                            | Unidad de medida.                                                                               |
| categoria_item_id     | bigint        | Sí       | FK → categoria_item                                                                                                                                                           | Categoría (opcional).                                                                           |
| item_catalogo_id      | bigint        | Sí       | FK → item_catalogo                                                                                                                                                            | Entrada del catálogo a la que corresponde la descripción.                                       |
| finalidad_uso         | varchar(200)  | Sí       | —                                                                                                                                                                             | Para qué se usa.                                                                                |
| foto                  | varchar(255)  | Sí       | —                                                                                                                                                                             | Ruta del archivo de imagen comprimida (máx. 1 MB, RNF05).                                       |
| marca_preferida       | varchar(80)   | Sí       | —                                                                                                                                                                             | Marca preferida.                                                                                |
| medida_especificacion | varchar(80)   | Sí       | —                                                                                                                                                                             | Medida o especificación (1/2", 15W40, talla 42).                                                |
| equipo_destino        | varchar(120)  | Sí       | —                                                                                                                                                                             | Equipo o máquina de destino.                                                                    |
| reemplaza_malogrado   | boolean       | No       | Por defecto: falso                                                                                                                                                            | Reemplaza a uno malogrado.                                                                      |
| perecible             | boolean       | No       | Por defecto: falso                                                                                                                                                            | Perecible: prioriza el traslado.                                                                |
| observacion           | text          | Sí       | —                                                                                                                                                                             | Observación del ítem.                                                                           |
| estado                | varchar(30)   | No       | Valores: REGISTRADO, EN_CONSULTA, POR_COMPRAR, EN_ALMACEN, POSTERGADO, DESPACHADO, RECIBIDO, RECIBIDO_CON_OBSERVACION, FALTANTE, NO_ENVIADO, ANULADO; Por defecto: REGISTRADO | Estado del ítem (D03 §8.1).                                                                     |
| descripcion_reemplazo | varchar(200)  | Sí       | —                                                                                                                                                                             | Marca Reemplazo: qué se enviará en su lugar (RN07).                                             |
| motivo_no_envio_id    | bigint        | Sí       | FK → motivo_no_envio                                                                                                                                                          | Motivo de No enviar (RN09).                                                                     |
| comentario_no_envio   | text          | Sí       | —                                                                                                                                                                             | Comentario de No enviar.                                                                        |
| motivo_postergacion   | varchar(200)  | Sí       | —                                                                                                                                                                             | Motivo de postergación (RF21).                                                                  |
| fecha_prevista        | date          | Sí       | —                                                                                                                                                                             | Fecha en que el ítem postergado vuelve a la bandeja.                                            |
| fecha_hora_compra     | timestamptz   | Sí       | —                                                                                                                                                                             | Fecha y hora de compra, automática y editable (RF18).                                           |
| proveedor             | varchar(120)  | Sí       | —                                                                                                                                                                             | Proveedor (opcional).                                                                           |
| monto_compra          | numeric(12,2) | Sí       | No negativo                                                                                                                                                                   | Monto comprado (RF22, deseable; sujeto a decisión, D03 §13). (Pendiente de confirmar: D03 §13.) |
| motivo_anulacion      | text          | Sí       | —                                                                                                                                                                             | Motivo de anulación del ítem (RN11).                                                            |
| fecha_anulacion       | timestamptz   | Sí       | —                                                                                                                                                                             | Fecha y hora de anulación.                                                                      |
| usuario_anulacion_id  | bigint        | Sí       | FK → public.usuario                                                                                                                                                           | Quien anuló el ítem.                                                                            |
| fecha_registro        | timestamptz   | No       | Por defecto: fecha y hora actual                                                                                                                                              | Cuándo se agregó la línea.                                                                      |
| usuario_registro_id   | bigint        | No       | FK → public.usuario                                                                                                                                                           | Quien agregó la línea.                                                                          |
| version               | integer       | No       | Mayor que cero; Por defecto: 1                                                                                                                                                | Bloqueo optimista (RN22): se incrementa en cada actualización.                                  |

### 6.18. pedidos.consulta_item

Preguntas de la oficina sobre un ítem y respuestas de la unidad minera (RF12, RN05). *Origen: D03 RF12, RF16; D04 HU02 CA7.*

| **Columna**          | **Tipo**    | **Nulo** | **Reglas**                       | **Descripción**                         |
|----------------------|-------------|----------|----------------------------------|-----------------------------------------|
| id                   | bigint      | No       | PK, identidad                    | Identificador interno (clave primaria). |
| pedido_item_id       | bigint      | No       | FK → pedido_item                 | Ítem consultado.                        |
| pregunta             | text        | No       | —                                | Pregunta de la oficina.                 |
| usuario_pregunta_id  | bigint      | No       | FK → public.usuario              | Quien preguntó.                         |
| fecha_pregunta       | timestamptz | No       | Por defecto: fecha y hora actual | Cuándo se preguntó.                     |
| respuesta            | text        | Sí       | —                                | Respuesta de la unidad minera.          |
| usuario_respuesta_id | bigint      | Sí       | FK → public.usuario              | Quien respondió.                        |
| fecha_respuesta      | timestamptz | Sí       | —                                | Cuándo se respondió.                    |

### 6.19. pedidos.asignacion_item

Responsables de compra o separación de un ítem y su reasignación (RF17). *Origen: D03 RF17.*

| **Columna**         | **Tipo**    | **Nulo** | **Reglas**                       | **Descripción**                                |
|---------------------|-------------|----------|----------------------------------|------------------------------------------------|
| id                  | bigint      | No       | PK, identidad                    | Identificador interno (clave primaria).        |
| pedido_item_id      | bigint      | No       | FK → pedido_item                 | Ítem asignado.                                 |
| usuario_asignado_id | bigint      | No       | FK → public.usuario              | Responsable.                                   |
| usuario_asigna_id   | bigint      | No       | FK → public.usuario              | Quien asignó.                                  |
| fecha_asignacion    | timestamptz | No       | Por defecto: fecha y hora actual | Cuándo se asignó.                              |
| fecha_retiro        | timestamptz | Sí       | —                                | Cuándo dejó de ser responsable (reasignación). |
| usuario_retiro_id   | bigint      | Sí       | FK → public.usuario              | Quien lo retiró.                               |

### 6.20. pedidos.historial_estado_item

Línea de tiempo del ítem: cada transición con evento, comentario, usuario y despacho (RF45, D03 §8). Tabla de solo inserción: no admite cambios ni borrado. *Origen: D03 RF45, §8.1.*

| **Columna**     | **Tipo**    | **Nulo** | **Reglas**                                                                                                                                           | **Descripción**                                                               |
|-----------------|-------------|----------|------------------------------------------------------------------------------------------------------------------------------------------------------|-------------------------------------------------------------------------------|
| id              | bigint      | No       | PK, identidad                                                                                                                                        | Identificador interno (clave primaria).                                       |
| pedido_item_id  | bigint      | No       | FK → pedido_item                                                                                                                                     | Ítem.                                                                         |
| estado_anterior | varchar(30) | Sí       | —                                                                                                                                                    | Estado previo (nulo al registrarse).                                          |
| estado_nuevo    | varchar(30) | No       | Valores: REGISTRADO, EN_CONSULTA, POR_COMPRAR, EN_ALMACEN, POSTERGADO, DESPACHADO, RECIBIDO, RECIBIDO_CON_OBSERVACION, FALTANTE, NO_ENVIADO, ANULADO | Estado resultante.                                                            |
| evento          | varchar(40) | No       | —                                                                                                                                                    | Evento de D03 §8.1 (COMPRAR, STOCK_ALMACEN, POSTERGAR, REEVALUAR, REVERTIR…). |
| comentario      | text        | Sí       | —                                                                                                                                                    | Comentario; obligatorio en reevaluar y revertir (RN08, RN25).                 |
| fecha_hora      | timestamptz | No       | Por defecto: fecha y hora actual                                                                                                                     | Momento de la transición.                                                     |
| usuario_id      | bigint      | Sí       | FK → public.usuario                                                                                                                                  | Usuario que la realizó (nulo si fue el sistema, p. ej. postergación vencida). |
| despacho_id     | bigint      | Sí       | FK → despacho                                                                                                                                        | Despacho relacionado, si lo hay.                                              |

### 6.21. pedidos.despacho

Guía de despacho entre la oficina y la unidad minera (RF24–RF28, RF54). *Origen: D03 RF24–RF28, RF54, §8.4, §9.4.*

| **Columna**          | **Tipo**     | **Nulo** | **Reglas**                                                        | **Descripción**                                                |
|----------------------|--------------|----------|-------------------------------------------------------------------|----------------------------------------------------------------|
| id                   | bigint       | No       | PK, identidad                                                     | Identificador interno (clave primaria).                        |
| codigo               | varchar(15)  | No       | Único; Formato DES-AAAA-NNNNN                                     | Código DES-AAAA-NNNNN.                                         |
| sentido              | varchar(15)  | No       | Valores: HACIA_MINA, HACIA_OFICINA                                | Hacia la unidad minera o hacia la oficina administrativa.      |
| estado               | varchar(15)  | No       | Valores: EN_TRANSITO, RECIBIDO, ANULADO; Por defecto: EN_TRANSITO | Estado (D03 §8.4).                                             |
| vehiculo_id          | bigint       | No       | FK → vehiculo                                                     | Vehículo.                                                      |
| chofer_id            | bigint       | No       | FK → chofer                                                       | Conductor de este despacho (por defecto, el habitual).         |
| fecha_hora_salida    | timestamptz  | No       | —                                                                 | Salida prevista; ajustable hasta la primera recepción.         |
| fecha_hora_llegada   | timestamptz  | Sí       | —                                                                 | Primera recepción registrada.                                  |
| numero_bultos        | smallint     | Sí       | No negativo                                                       | Número de bultos.                                              |
| observacion          | text         | Sí       | —                                                                 | Observación.                                                   |
| motivo_sin_carga     | varchar(200) | Sí       | —                                                                 | Motivo de un despacho sin ítems ni equipos.                    |
| motivo_anulacion     | text         | Sí       | —                                                                 | Motivo de anulación (RF54).                                    |
| fecha_anulacion      | timestamptz  | Sí       | —                                                                 | Fecha y hora de anulación.                                     |
| usuario_anulacion_id | bigint       | Sí       | FK → public.usuario                                               | Quien anuló.                                                   |
| fecha_registro       | timestamptz  | No       | Por defecto: fecha y hora actual                                  | Registro en el servidor.                                       |
| usuario_registro_id  | bigint       | No       | FK → public.usuario                                               | Quien registró el despacho.                                    |
| version              | integer      | No       | Mayor que cero; Por defecto: 1                                    | Bloqueo optimista (RN22): se incrementa en cada actualización. |

### 6.22. pedidos.despacho_detalle

Carga del despacho: un ítem o un equipo por fila, con la cantidad enviada y su recepción (RF25, RF29, RF36). *Origen: D03 RF25, RF29, RF36, RN23, RN24, §9.6.*

| **Columna**            | **Tipo**      | **Nulo** | **Reglas**                                                                        | **Descripción**                             |
|------------------------|---------------|----------|-----------------------------------------------------------------------------------|---------------------------------------------|
| id                     | bigint        | No       | PK, identidad                                                                     | Identificador interno (clave primaria).     |
| despacho_id            | bigint        | No       | FK → despacho                                                                     | Despacho.                                   |
| pedido_item_id         | bigint        | Sí       | FK → pedido_item                                                                  | Ítem enviado (solo hacia la unidad minera). |
| orden_mantenimiento_id | bigint        | Sí       | FK → orden_mantenimiento                                                          | Equipo enviado, identificado por su orden.  |
| cantidad_enviada       | numeric(12,3) | No       | Mayor que cero; Por defecto: 1                                                    | Cantidad enviada (1 para un equipo).        |
| cantidad_recibida      | numeric(12,3) | Sí       | No negativa                                                                       | Cantidad recibida (RN24).                   |
| estado_recepcion       | varchar(12)   | No       | Valores: PENDIENTE, CONFORME, FALTANTE, DANADO, DIFERENTE; Por defecto: PENDIENTE | Conforme, faltante, dañado o diferente.     |
| comentario_recepcion   | text          | Sí       | —                                                                                 | Obligatorio si llegó dañado o diferente.    |
| fecha_recepcion        | timestamptz   | Sí       | —                                                                                 | Cuándo se registró la recepción.            |
| usuario_recepcion_id   | bigint        | Sí       | FK → public.usuario                                                               | Quien recibió.                              |

### 6.23. pedidos.equipo

Equipos de la unidad minera que pasan por mantenimiento (RF33). Su ubicación se calcula desde su orden abierta. *Origen: D03 RF33, RF38, RF40; D04 HU07 CA1.2, CA6.1.*

| **Columna**         | **Tipo**    | **Nulo** | **Reglas**                       | **Descripción**                                                               |
|---------------------|-------------|----------|----------------------------------|-------------------------------------------------------------------------------|
| id                  | bigint      | No       | PK, identidad                    | Identificador interno (clave primaria).                                       |
| tipo_equipo_id      | bigint      | No       | FK → tipo_equipo                 | Tipo de equipo.                                                               |
| marca               | varchar(60) | Sí       | —                                | Marca (opcional, HU07 CA1.2).                                                 |
| modelo              | varchar(60) | Sí       | —                                | Modelo (opcional).                                                            |
| codigo_interno      | varchar(30) | Sí       | —                                | Código interno de la empresa (opcional).                                      |
| numero_serie        | varchar(60) | Sí       | —                                | Número de serie del fabricante (opcional).                                    |
| fecha_baja          | timestamptz | Sí       | —                                | Fecha de baja definitiva (RF38).                                              |
| motivo_baja         | text        | Sí       | —                                | Motivo de la baja.                                                            |
| activo              | boolean     | No       | Por defecto: verdadero           | Baja lógica: FALSE oculta el registro en los formularios sin borrarlo (RN19). |
| fecha_creacion      | timestamptz | No       | Por defecto: fecha y hora actual | Fecha y hora de registro (servidor).                                          |
| usuario_creacion_id | bigint      | No       | FK → public.usuario              | Quien lo registró.                                                            |

### 6.24. pedidos.orden_mantenimiento

Orden de mantenimiento de un equipo desde la falla hasta que vuelve a operar o se da de baja (RF32–RF39). *Origen: D03 RF32–RF39, RN26, §8.2, §9.7.*

| **Columna**        | **Tipo**     | **Nulo** | **Reglas**                                                                                                                                           | **Descripción**                                                |
|--------------------|--------------|----------|------------------------------------------------------------------------------------------------------------------------------------------------------|----------------------------------------------------------------|
| id                 | bigint       | No       | PK, identidad                                                                                                                                        | Identificador interno (clave primaria).                        |
| codigo             | varchar(15)  | No       | Único; Formato MAN-AAAA-NNNNN                                                                                                                        | Código MAN-AAAA-NNNNN.                                         |
| equipo_id          | bigint       | No       | FK → equipo                                                                                                                                          | Equipo.                                                        |
| estado             | varchar(25)  | No       | Valores: REPORTADO, EN_TRASLADO_A_OFICINA, EN_OFICINA, EN_TALLER, EN_ALMACEN, EN_TRASLADO_A_MINA, EN_OPERACION, DADO_DE_BAJA; Por defecto: REPORTADO | Estado (D03 §8.2).                                             |
| falla_observada    | text         | No       | —                                                                                                                                                    | Qué ocurrió.                                                   |
| posible_causa      | varchar(250) | Sí       | —                                                                                                                                                    | Posible causa.                                                 |
| fecha_falla        | date         | No       | —                                                                                                                                                    | Fecha de la falla.                                             |
| detiene_operacion  | boolean      | No       | —                                                                                                                                                    | Si detiene la operación (prioridad).                           |
| foto               | varchar(255) | Sí       | —                                                                                                                                                    | Ruta de la fotografía.                                         |
| taller_externo_id  | bigint       | Sí       | FK → taller_externo                                                                                                                                  | Taller actual o último (obligatorio en EN_TALLER).             |
| comentario_recojo  | text         | Sí       | —                                                                                                                                                    | Comentario al recoger del taller.                              |
| fecha_reporte      | timestamptz  | No       | Por defecto: fecha y hora actual                                                                                                                     | Registro del reporte.                                          |
| fecha_cierre       | timestamptz  | Sí       | —                                                                                                                                                    | Cierre (EN_OPERACION o DADO_DE_BAJA).                          |
| usuario_reporta_id | bigint       | No       | FK → public.usuario                                                                                                                                  | Quien reportó la falla.                                        |
| version            | integer      | No       | Mayor que cero; Por defecto: 1                                                                                                                       | Bloqueo optimista (RN22): se incrementa en cada actualización. |

### 6.25. pedidos.historial_estado_orden

Transiciones de la orden con responsable de cada etapa; base del cálculo de tiempos (RF34, RF35, RF39). Tabla de solo inserción: no admite cambios ni borrado. *Origen: D03 RF34, RF35, RF39, §8.2; D04 HU07 CA3.*

| **Columna**            | **Tipo**     | **Nulo** | **Reglas**                                                                                                                   | **Descripción**                                     |
|------------------------|--------------|----------|------------------------------------------------------------------------------------------------------------------------------|-----------------------------------------------------|
| id                     | bigint       | No       | PK, identidad                                                                                                                | Identificador interno (clave primaria).             |
| orden_mantenimiento_id | bigint       | No       | FK → orden_mantenimiento                                                                                                     | Orden.                                              |
| estado_anterior        | varchar(25)  | Sí       | —                                                                                                                            | Estado previo (nulo al reportar).                   |
| estado_nuevo           | varchar(25)  | No       | Valores: REPORTADO, EN_TRASLADO_A_OFICINA, EN_OFICINA, EN_TALLER, EN_ALMACEN, EN_TRASLADO_A_MINA, EN_OPERACION, DADO_DE_BAJA | Estado resultante.                                  |
| evento                 | varchar(40)  | No       | —                                                                                                                            | Evento de D03 §8.2.                                 |
| comentario             | text         | Sí       | —                                                                                                                            | Comentario.                                         |
| fecha_hora             | timestamptz  | No       | Por defecto: fecha y hora actual                                                                                             | Momento de la transición.                           |
| usuario_id             | bigint       | No       | FK → public.usuario                                                                                                          | Usuario que registró (o que encargó a un tercero).  |
| usuario_responsable_id | bigint       | Sí       | FK → public.usuario                                                                                                          | Usuario responsable de la etapa.                    |
| responsable_tercero    | varchar(120) | Sí       | —                                                                                                                            | Nombre del tercero responsable, por encargo (RF35). |
| despacho_id            | bigint       | Sí       | FK → despacho                                                                                                                | Despacho relacionado.                               |
| taller_externo_id      | bigint       | Sí       | FK → taller_externo                                                                                                          | Taller de la etapa.                                 |

### 6.26. pedidos.evento_auditoria

Auditoría de solo inserción de toda creación, modificación, cambio de estado o anulación (RF44, RNF12, HT02). Tabla de solo inserción: no admite cambios ni borrado. *Origen: D03 RF44, RF47, RNF12; D04 HT02 CA4; D06 ADR-08.*

| **Columna**        | **Tipo**    | **Nulo** | **Reglas**                                                                                    | **Descripción**                                |
|--------------------|-------------|----------|-----------------------------------------------------------------------------------------------|------------------------------------------------|
| id                 | bigint      | No       | PK, identidad                                                                                 | Identificador interno (clave primaria).        |
| fecha_hora         | timestamptz | No       | Por defecto: fecha y hora actual                                                              | Momento de la operación.                       |
| usuario_id         | bigint      | Sí       | FK → public.usuario                                                                           | Usuario (nulo si fue el sistema).              |
| accion             | varchar(20) | No       | Valores: CREAR, MODIFICAR, CAMBIAR_ESTADO, ANULAR, DESACTIVAR, INICIAR_SESION, SESION_FALLIDA | Tipo de operación.                             |
| entidad            | varchar(60) | No       | —                                                                                             | Tabla afectada.                                |
| entidad_id         | bigint      | No       | —                                                                                             | Identificador del registro afectado.           |
| codigo_entidad     | varchar(20) | Sí       | —                                                                                             | Código legible (PED-, DES-, MAN-) para buscar. |
| valores_anteriores | jsonb       | Sí       | —                                                                                             | Valores antes del cambio.                      |
| valores_nuevos     | jsonb       | Sí       | —                                                                                             | Valores después del cambio.                    |
| motivo             | text        | Sí       | —                                                                                             | Motivo de negocio, si lo hubo.                 |
| direccion_ip       | inet        | Sí       | —                                                                                             | Dirección IP de origen.                        |

### 6.27. pedidos.notificacion

Bandeja interna de notificaciones y estado de su envío push (RF41–RF43). *Origen: D03 RF41–RF43; D06 ADR-06.*

| **Columna**            | **Tipo**     | **Nulo** | **Reglas**                                                                                                                                                                     | **Descripción**                               |
|------------------------|--------------|----------|--------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|-----------------------------------------------|
| id                     | bigint       | No       | PK, identidad                                                                                                                                                                  | Identificador interno (clave primaria).       |
| usuario_destino_id     | bigint       | No       | FK → public.usuario                                                                                                                                                            | Destinatario.                                 |
| tipo                   | varchar(25)  | No       | Valores: PEDIDO_NUEVO, PEDIDO_URGENTE, ASIGNACION, CONSULTA, RESPUESTA_CONSULTA, NO_ENVIO, POSTERGACION, ANULACION_ITEM, DESPACHO, FALTANTE, ORDEN_MANTENIMIENTO, ALERTA_PLAZO | Evento que la origina (RF41, RF43).           |
| titulo                 | varchar(120) | No       | —                                                                                                                                                                              | Título corto.                                 |
| mensaje                | varchar(300) | No       | —                                                                                                                                                                              | Texto.                                        |
| enlace                 | varchar(200) | Sí       | —                                                                                                                                                                              | Ruta interna de la aplicación a la que lleva. |
| pedido_id              | bigint       | Sí       | FK → pedido                                                                                                                                                                    | Pedido relacionado.                           |
| despacho_id            | bigint       | Sí       | FK → despacho                                                                                                                                                                  | Despacho relacionado.                         |
| orden_mantenimiento_id | bigint       | Sí       | FK → orden_mantenimiento                                                                                                                                                       | Orden relacionada.                            |
| fecha_creacion         | timestamptz  | No       | Por defecto: fecha y hora actual                                                                                                                                               | Fecha y hora de registro (servidor).          |
| fecha_lectura          | timestamptz  | Sí       | —                                                                                                                                                                              | Cuándo la leyó el destinatario.               |
| estado_envio           | varchar(15)  | No       | Valores: PENDIENTE, ENVIADA, FALLIDA, SIN_SUSCRIPCION; Por defecto: PENDIENTE                                                                                                  | Resultado del envío push.                     |
| intentos               | smallint     | No       | No negativo; Por defecto: 0                                                                                                                                                    | Intentos de envío push.                       |
| fecha_envio            | timestamptz  | Sí       | —                                                                                                                                                                              | Envío push exitoso.                           |

### 6.28. pedidos.contador_correlativo

Último número de cada serie de códigos por año, con bloqueo de fila (HT02 CA2, CA3). *Origen: D04 HT02 CA2, CA3; D06 ADR-07.*

| **Columna**  | **Tipo**   | **Nulo** | **Reglas**                       | **Descripción**                         |
|--------------|------------|----------|----------------------------------|-----------------------------------------|
| id           | bigint     | No       | PK, identidad                    | Identificador interno (clave primaria). |
| prefijo      | varchar(3) | No       | Valores: PED, DES, MAN           | Serie.                                  |
| anio         | smallint   | No       | Entre 2026 y 2100                | Año de la serie (hora de Lima).         |
| ultimo_valor | integer    | No       | Entre 0 y 99 999; Por defecto: 0 | Último número entregado.                |

### 6.29. public.rol

Roles de la base de la tesis LogisticaMinera. Solo lectura para este sistema. Estructura a confirmar con la copia real de la base. *Origen: D06 ADR-04; modelo-datos-pedidos.md §1.*

| **Columna** | **Tipo**    | **Nulo** | **Reglas**    | **Descripción**                         |
|-------------|-------------|----------|---------------|-----------------------------------------|
| id          | bigint      | No       | PK, identidad | Identificador interno (clave primaria). |
| nombre      | varchar(50) | No       | Único         | Nombre del rol en la tesis.             |

### 6.30. public.usuario

Usuarios de la base de la tesis LogisticaMinera. El sistema los lee y el Administrador los crea y edita (RF03), sin cambiar la estructura. Estructura a confirmar. *Origen: D06 ADR-04; D04 HT01 CA2.1–CA2.4.*

| **Columna**    | **Tipo**     | **Nulo** | **Reglas**             | **Descripción**                                     |
|----------------|--------------|----------|------------------------|-----------------------------------------------------|
| id             | bigint       | No       | PK, identidad          | Identificador interno (clave primaria).             |
| nombre_usuario | varchar(50)  | No       | Único                  | Nombre de usuario para iniciar sesión (HU01 CA2.2). |
| correo         | varchar(120) | No       | Único                  | Correo para recuperar la contraseña (RF04).         |
| nombres        | varchar(80)  | No       | —                      | Nombres.                                            |
| apellidos      | varchar(80)  | No       | —                      | Apellidos.                                          |
| clave          | varchar(128) | No       | —                      | Contraseña cifrada (nunca en texto plano).          |
| activo         | boolean      | No       | Por defecto: verdadero | Usuario habilitado.                                 |
| rol_id         | bigint       | Sí       | FK → public.rol        | Rol en la tesis.                                    |

## 7. REGLAS DE INTEGRIDAD

### 7.1. Integridad de entidad y referencial

- Cada tabla tiene clave primaria «id» (bigint con identidad). Los códigos visibles (PED-, DES-, MAN-) son claves alternas únicas.
- Las 57 claves foráneas usan ON DELETE RESTRICT y ON UPDATE RESTRICT: no se puede borrar un registro que otro usa, lo que refuerza la baja lógica (RN19).
- Las claves foráneas hacia public.usuario y public.rol apuntan a tablas de la tesis; en producción se crean contra la base real de la tesis y en desarrollo contra las tablas de prueba del script 01.

### 7.2. Reglas entre columnas (CHECK de tabla)

Además de los valores permitidos de cada columna (sección 6), la base de datos verifica las siguientes reglas, tomadas del D03:

| **Tabla**              | **Regla**                                                                                           | **Expresión SQL**                                                                                                            |
|------------------------|-----------------------------------------------------------------------------------------------------|------------------------------------------------------------------------------------------------------------------------------|
| vehiculo               | Un vehículo alquilado o de terceros indica su propietario (RF27).                                   | titularidad = 'PROPIO' OR propietario IS NOT NULL                                                                            |
| pedido                 | Un pedido urgente exige motivo de urgencia (D03 §9.1).                                              | tipo \<\> 'URGENTE' OR motivo_urgencia IS NOT NULL                                                                           |
| pedido                 | La fecha necesaria no puede ser anterior al día de creación (D03 §9.1).                             | fecha_necesaria \>= (fecha_hora_dispositivo AT TIME ZONE 'America/Lima')::date                                               |
| pedido                 | Toda anulación lleva motivo y usuario (RN11, RF54).                                                 | fecha_anulacion IS NULL OR (motivo_anulacion IS NOT NULL AND usuario_anulacion_id IS NOT NULL)                               |
| pedido                 | Un pedido recibido por llamada o mensajería lo registra la oficina a nombre del solicitante (RN20). | canal = 'SISTEMA' OR usuario_registro_id \<\> usuario_solicitante_id                                                         |
| pedido_item            | Una línea derivada indica su ítem de origen y cómo se originó.                                      | (item_origen_id IS NULL) = (tipo_origen IS NULL)                                                                             |
| pedido_item            | No enviar exige motivo (RN09).                                                                      | estado \<\> 'NO_ENVIADO' OR motivo_no_envio_id IS NOT NULL                                                                   |
| pedido_item            | Postergar exige motivo y fecha prevista (RF21).                                                     | estado \<\> 'POSTERGADO' OR (motivo_postergacion IS NOT NULL AND fecha_prevista IS NOT NULL)                                 |
| pedido_item            | Un ítem anulado lleva motivo, fecha y usuario (RN11).                                               | estado \<\> 'ANULADO' OR (motivo_anulacion IS NOT NULL AND fecha_anulacion IS NOT NULL AND usuario_anulacion_id IS NOT NULL) |
| pedido_item            | El reemplazo solo se marca al decidir compra o almacén (RN07).                                      | descripcion_reemplazo IS NULL OR estado NOT IN ('REGISTRADO', 'EN_CONSULTA')                                                 |
| pedido_item            | Un ítem no puede originarse de sí mismo.                                                            | item_origen_id IS NULL OR item_origen_id \<\> id                                                                             |
| consulta_item          | Una respuesta lleva fecha y usuario.                                                                | (respuesta IS NULL) = (fecha_respuesta IS NULL) AND (respuesta IS NULL) = (usuario_respuesta_id IS NULL)                     |
| consulta_item          | La respuesta no puede estar vacía.                                                                  | respuesta IS NULL OR length(trim(respuesta)) \> 0                                                                            |
| asignacion_item        | El retiro de un responsable lleva fecha y usuario.                                                  | (fecha_retiro IS NULL) = (usuario_retiro_id IS NULL)                                                                         |
| despacho               | Solo un despacho anulado tiene fecha de anulación.                                                  | (estado = 'ANULADO') = (fecha_anulacion IS NOT NULL)                                                                         |
| despacho               | Toda anulación lleva motivo y usuario (RN11, RF54).                                                 | fecha_anulacion IS NULL OR (motivo_anulacion IS NOT NULL AND usuario_anulacion_id IS NOT NULL)                               |
| despacho               | Un despacho recibido tiene fecha y hora de llegada.                                                 | estado \<\> 'RECIBIDO' OR fecha_hora_llegada IS NOT NULL                                                                     |
| despacho_detalle       | Cada fila de carga lleva un ítem o un equipo, no ambos ni ninguno.                                  | num_nonnulls(pedido_item_id, orden_mantenimiento_id) = 1                                                                     |
| despacho_detalle       | No se recibe más de lo enviado (RN24).                                                              | cantidad_recibida IS NULL OR cantidad_recibida \<= cantidad_enviada                                                          |
| despacho_detalle       | Dañado o diferente exige comentario (RF29).                                                         | estado_recepcion NOT IN ('DANADO', 'DIFERENTE') OR comentario_recepcion IS NOT NULL                                          |
| despacho_detalle       | Una recepción registrada tiene fecha.                                                               | (estado_recepcion = 'PENDIENTE') = (fecha_recepcion IS NULL)                                                                 |
| despacho_detalle       | Una recepción registrada tiene usuario.                                                             | (fecha_recepcion IS NULL) = (usuario_recepcion_id IS NULL)                                                                   |
| despacho_detalle       | Un equipo se envía de uno en uno.                                                                   | orden_mantenimiento_id IS NULL OR cantidad_enviada = 1                                                                       |
| equipo                 | La baja de un equipo lleva motivo (RF38).                                                           | (fecha_baja IS NULL) = (motivo_baja IS NULL)                                                                                 |
| equipo                 | Un equipo dado de baja queda inactivo (HU07 CA6.1).                                                 | fecha_baja IS NULL OR activo = false                                                                                         |
| orden_mantenimiento    | Una orden en taller indica el taller (RF37).                                                        | estado \<\> 'EN_TALLER' OR taller_externo_id IS NOT NULL                                                                     |
| orden_mantenimiento    | Solo una orden cerrada tiene fecha de cierre.                                                       | (estado IN ('EN_OPERACION', 'DADO_DE_BAJA')) = (fecha_cierre IS NOT NULL)                                                    |
| orden_mantenimiento    | La falla no puede ser posterior al reporte.                                                         | fecha_falla \<= (fecha_reporte AT TIME ZONE 'America/Lima')::date                                                            |
| historial_estado_orden | La etapa tiene un responsable usuario o un tercero, no ambos (RF35).                                | num_nonnulls(usuario_responsable_id, responsable_tercero) \<= 1                                                              |
| notificacion           | Una notificación se refiere a lo sumo a un pedido, un despacho o una orden.                         | num_nonnulls(pedido_id, despacho_id, orden_mantenimiento_id) \<= 1                                                           |

### 7.3. Unicidad

| **Regla**                                                            | **Cómo se implementa**                                                                                                                                                  | **Origen**        |
|----------------------------------------------------------------------|-------------------------------------------------------------------------------------------------------------------------------------------------------------------------|-------------------|
| Códigos PED, DES y MAN únicos                                        | UNIQUE en codigo                                                                                                                                                        | RN18              |
| Un pedido no se duplica al reenviarse sin conexión                   | UNIQUE en pedido.uuid_cliente                                                                                                                                           | RF08, RNF06       |
| Nombres de catálogo sin duplicados por mayúsculas, tildes o espacios | Índice único sobre pedidos.normalizar(nombre) en unidad_medida, categoria_item, item_catalogo, motivo_no_envio, frente_area, tipo_equipo, tipo_vehiculo, taller_externo | HT01 CA4.3, CA5.2 |
| Una sola orden abierta por equipo                                    | Índice único parcial ux_orden_abierta_por_equipo (estado distinto de EN_OPERACION y DADO_DE_BAJA)                                                                       | RN26              |
| Un responsable vigente por ítem y usuario                            | Índice único parcial ux_asignacion_vigente (sin fecha de retiro)                                                                                                        | RF17              |
| Una consulta abierta por ítem                                        | Índice único parcial ux_consulta_abierta (sin respuesta)                                                                                                                | RF12, RN05        |
| Código interno, número de serie y DNI sin repetir                    | Índices únicos parciales cuando el dato existe                                                                                                                          | D03 §9.5, §9.7    |
| Un ítem o equipo una sola vez por despacho                           | UNIQUE (despacho_id, pedido_item_id) y (despacho_id, orden_mantenimiento_id)                                                                                            | D03 §9.4          |
| Una lectura por usuario y pedido                                     | UNIQUE (pedido_id, usuario_id)                                                                                                                                          | RF15              |
| Un contador por serie y año                                          | UNIQUE (prefijo, anio)                                                                                                                                                  | HT02 CA2, CA3     |

### 7.4. Dominios de estados

| **Columna**                       | **Valores permitidos**                                                                                                                      | **Fuente** |
|-----------------------------------|---------------------------------------------------------------------------------------------------------------------------------------------|------------|
| pedido_item.estado                | REGISTRADO, EN_CONSULTA, POR_COMPRAR, EN_ALMACEN, POSTERGADO, DESPACHADO, RECIBIDO, RECIBIDO_CON_OBSERVACION, FALTANTE, NO_ENVIADO, ANULADO | D03 §8.1   |
| pedido.estado                     | ENVIADO, LEIDO, EN_ATENCION, DESPACHO_PARCIAL, DESPACHADO, RECIBIDO_CON_PENDIENTES, CERRADO, ANULADO (BORRADOR existe solo en el celular)   | D03 §8.3   |
| despacho.estado                   | EN_TRANSITO, RECIBIDO, ANULADO                                                                                                              | D03 §8.4   |
| orden_mantenimiento.estado        | REPORTADO, EN_TRASLADO_A_OFICINA, EN_OFICINA, EN_TALLER, EN_ALMACEN, EN_TRASLADO_A_MINA, EN_OPERACION, DADO_DE_BAJA                         | D03 §8.2   |
| despacho_detalle.estado_recepcion | PENDIENTE, CONFORME, FALTANTE, DANADO, DIFERENTE                                                                                            | D03 §9.6   |
| despacho.sentido                  | HACIA_MINA, HACIA_OFICINA                                                                                                                   | D03 RF24   |
| pedido.tipo                       | REGULAR, SEMANAL_VIVERES, URGENTE                                                                                                           | D03 §9.1   |
| pedido.canal                      | SISTEMA, LLAMADA, MENSAJERIA                                                                                                                | D03 RF09   |
| usuario_perfil.perfil             | UNIDAD_MINERA, OFICINA, ADMINISTRADOR                                                                                                       | D03 RF02   |

*Las transiciones permitidas entre estados (qué estado puede seguir a cuál y quién puede hacerlo) se validan en la capa de servicios y se modelan con diagramas de estados en el D08.*

### 7.5. Códigos correlativos por año

Los códigos PED-AAAA-NNNNN, DES-AAAA-NNNNN y MAN-AAAA-NNNNN se obtienen con la función pedidos.siguiente_correlativo(prefijo, momento). La función crea la fila del año si no existe, la bloquea con SELECT … FOR UPDATE, incrementa el número y devuelve el código, todo dentro de la misma transacción que registra el pedido, el despacho o la orden. Así dos registros simultáneos nunca reciben el mismo número y, si la transacción falla, el número no se consume. El año se toma con la hora de Lima, de modo que el reinicio ocurre a la medianoche del 1 de enero en Perú (RN18, HT02 CA2 y CA3, D06 ADR-07).

### 7.6. Auditoría e historiales de solo inserción

Las tablas evento_auditoria, historial_estado_pedido, historial_estado_item e historial_estado_orden solo admiten inserción. Se protegen de dos formas (RNF12, HT02 CA4, D06 ADR-08): el usuario de la aplicación no tiene permiso UPDATE, DELETE ni TRUNCATE sobre ellas, y un disparador rechaza cualquier UPDATE, DELETE o TRUNCATE aunque lo intente el propietario del esquema.

### 7.7. Concurrencia

Las tablas pedido, pedido_item, despacho y orden_mantenimiento tienen la columna version. Cada actualización se hace con la condición «WHERE id = … AND version = …» e incrementa la versión; si otra persona modificó el registro antes, la actualización no afecta filas y el sistema pide actualizar la información (RN22). Este control se implementa en la capa de repositorios de Django (D06).

## 8. NORMALIZACIÓN

El modelo se normalizó hasta la tercera forma normal (3FN). A continuación se explica cómo se cumple cada forma con ejemplos del propio sistema.

### 8.1. Primera forma normal (1FN)

Cada columna guarda un solo valor y no hay grupos repetidos. Por ejemplo, un pedido no guarda sus ítems en columnas item1, item2…; cada ítem es una fila de pedido_item. Del mismo modo, los responsables de un ítem son filas de asignacion_item y las consultas son filas de consulta_item. Las columnas jsonb de la auditoría guardan una fotografía de los valores anteriores y nuevos de una operación: no se consultan ni se actualizan por partes, por lo que no rompen la 1FN para los fines del sistema.

### 8.2. Segunda forma normal (2FN)

Todas las tablas tienen una clave primaria simple (id), por lo que ningún dato puede depender solo de una parte de la clave. En las tablas con claves alternas compuestas, como pedido_lectura (pedido_id, usuario_id) o contador_correlativo (prefijo, anio), las demás columnas dependen de la combinación completa: la fecha de lectura depende del pedido y del usuario que lo leyó, y el último valor depende de la serie y del año.

### 8.3. Tercera forma normal (3FN)

Ninguna columna que no sea clave depende de otra columna que no sea clave. Los casos que se revisaron fueron:

| **Dato**                                  | **Dependencia transitiva que se evitó**     | **Solución**                                                                      |
|-------------------------------------------|---------------------------------------------|-----------------------------------------------------------------------------------|
| Clase del vehículo                        | vehículo → tipo → clase                     | La clase está en tipo_vehiculo; la vista v_vehiculo la muestra junto al vehículo. |
| Ubicación del equipo                      | equipo → orden abierta → estado → ubicación | Se calcula con la vista v_equipo_ubicacion.                                       |
| Nombre de la unidad de medida o categoría | ítem → unidad → nombre                      | El ítem guarda solo unidad_medida_id y categoria_item_id.                         |
| Datos del conductor en el despacho        | despacho → conductor → nombre, DNI          | El despacho guarda chofer_id; la guía imprime los datos por la relación.          |
| Decisión del ítem                         | ítem → estado → decisión                    | No se guarda; la decisión es el evento del historial del ítem.                    |
| Sede del usuario                          | usuario → perfil → sede                     | No se guarda; se deduce del perfil.                                               |
| Tiempo de cada etapa de una orden         | historial → fecha de la etapa siguiente     | Se calcula con la vista v_tiempo_etapa_orden.                                     |

### 8.4. Desnormalizaciones controladas

Se mantienen dos datos que podrían calcularse, por las razones siguientes:

- **pedido.estado**: depende de los estados de sus ítems (D03 §8.3). Se guarda porque las bandejas de la oficina y de la mina filtran y ordenan por estado en cada consulta (RF13, RF14) y calcularlo para cada fila haría lentas las listas con la conexión satelital (RNF04). Para que no se contradiga con sus ítems, solo lo actualiza el servicio de dominio después de cada cambio de un ítem, usando la función calcular_estado_pedido, en la misma transacción; las pruebas P13 a P16 verifican el cálculo.
- **Historial y auditoría**: el estado actual de un ítem, pedido u orden también figura en la última fila de su historial, y la auditoría repite valores de las operaciones. Es una duplicación intencional para conservar la línea de tiempo (RF45) y el registro inalterable que exige el RNF12; esas tablas no se actualizan nunca, por lo que no hay riesgo de que se contradigan con el tiempo.

## 9. ÍNDICES

Además de los índices de las claves primarias y de las restricciones UNIQUE, se crean 87 índices en el script 04: uno por cada clave foránea, los índices únicos de la sección 7.3 y los índices para las consultas más frecuentes.

| **Índice**                      | **Tabla y columnas**                                        | **Consulta a la que sirve**                          |
|---------------------------------|-------------------------------------------------------------|------------------------------------------------------|
| ix_pedido_estado_fecha          | pedido (estado, fecha_registro DESC)                        | Bandejas de pedidos por estado (RF13, RF14)          |
| ix_pedido_fecha_necesaria       | pedido (fecha_necesaria)                                    | Pedidos por fecha en que se necesitan                |
| ix_pedido_item_estado           | pedido_item (estado)                                        | Bandeja de atención por estado del ítem              |
| ix_pedido_item_postergado       | pedido_item (fecha_prevista) solo POSTERGADO                | Retorno de postergados a la bandeja (RF21)           |
| ix_pedido_item_descripcion_trgm | pedido_item, GIN trigramas sobre la descripción normalizada | Búsqueda por descripción de ítem (RF46)              |
| ix_item_catalogo_nombre_trgm    | item_catalogo, GIN trigramas sobre el nombre normalizado    | Sugerencias al escribir (RF07)                       |
| ix_despacho_vehiculo_salida     | despacho (vehiculo_id, fecha_hora_salida DESC)              | Historial por vehículo (HU05 CA4.1)                  |
| ix_despacho_detalle_pendiente   | despacho_detalle (despacho_id) solo PENDIENTE               | Recepciones pendientes en la mina (RF29)             |
| ix_orden_estado                 | orden_mantenimiento (estado, fecha_reporte DESC)            | Equipos en mantenimiento por estado (RF40)           |
| ix_historial\_\*\_fecha         | historiales (id del padre, fecha_hora)                      | Líneas de tiempo (RF45) y reportes de tiempos (RF51) |
| ix_auditoria\_\*                | evento_auditoria (entidad, usuario, fecha, código)          | Consulta de auditoría con filtros (RF47)             |
| ix_notificacion_no_leida        | notificacion (usuario, fecha) sin leer                      | Contador y bandeja de notificaciones (RF42)          |
| ix_notificacion_push_pendiente  | notificacion (fecha) con envío PENDIENTE                    | Reintento de envíos push (D06 ADR-06)                |

*La búsqueda por texto usa la extensión pg_trgm, que encuentra coincidencias parciales («pala» encuentra «Pala tipo cuchara»), y la función pedidos.normalizar, que quita tildes con la extensión unaccent.*

## 10. FUNCIONES, DISPARADORES Y VISTAS

| **Objeto**                                      | **Tipo**              | **Qué hace**                                                                                                                      | **Origen**        |
|-------------------------------------------------|-----------------------|-----------------------------------------------------------------------------------------------------------------------------------|-------------------|
| pedidos.normalizar(texto)                       | Función               | Devuelve el texto en minúsculas, sin tildes y con espacios simples. Se usa en los índices únicos de catálogos y en las búsquedas. | HT01 CA4.3, CA5.2 |
| pedidos.siguiente_correlativo(prefijo, momento) | Función               | Entrega el siguiente código PED, DES o MAN del año con bloqueo de fila (sección 7.5).                                             | RN18, HT02        |
| pedidos.calcular_estado_pedido(pedido_id)       | Función               | Calcula el estado del pedido a partir de sus ítems y recepciones según D03 §8.3.                                                  | RF23              |
| pedidos.rechazar_cambio()                       | Función de disparador | Rechaza UPDATE, DELETE y TRUNCATE en las tablas de solo inserción.                                                                | RNF12             |
| tg\_\*\_solo_insercion, tg\_\*\_sin_truncate    | Disparadores (8)      | Aplican rechazar_cambio a la auditoría y a los tres historiales.                                                                  | HT02 CA4          |
| v_equipo_ubicacion                              | Vista                 | Ubicación y estado actuales de cada equipo (unidad minera, en tránsito, oficina, taller o dado de baja).                          | RF40              |
| v_tiempo_etapa_orden                            | Vista                 | Inicio, fin y duración de cada etapa de cada orden de mantenimiento.                                                              | RF39              |
| v_pedido_resumen                                | Vista                 | Ítems vigentes, recibidos y faltantes de cada pedido.                                                                             | RF23, RF51        |
| v_vehiculo                                      | Vista                 | Vehículo con su tipo, clase y conductor habitual.                                                                                 | D03 §9.5          |

El orden de evaluación de calcular_estado_pedido es: ANULADO (pedido anulado o todos sus ítems anulados), CERRADO (todos los ítems vigentes recibidos o no enviados), RECIBIDO_CON_PENDIENTES (ya hubo una recepción y quedan ítems pendientes), DESPACHADO, DESPACHO_PARCIAL, EN_ATENCION (algún ítem con decisión), LEIDO (alguien de la oficina lo leyó) y ENVIADO.

## 11. SEGURIDAD Y PERMISOS DE LA BASE DE DATOS

| **Rol de PostgreSQL** | **Uso**                                                                               | **Permisos**                                                                                                                                    |
|-----------------------|---------------------------------------------------------------------------------------|-------------------------------------------------------------------------------------------------------------------------------------------------|
| pedidos_propietario   | Dueño del esquema; lo usan las migraciones de Django y los scripts de este documento. | Crea y modifica la estructura. Aun así, los disparadores le impiden alterar la auditoría y los historiales.                                     |
| pedidos_app           | Usuario con el que se conecta la aplicación en funcionamiento.                        | SELECT, INSERT y UPDATE en las tablas; sin DELETE en ninguna; solo SELECT e INSERT en la auditoría y los historiales; EXECUTE en las funciones. |

- Las contraseñas de ambos roles no se escriben en los scripts: se pasan como variables al ejecutar psql y en el servidor se guardan en el archivo de variables de entorno (D06, ADR-12).
- Las contraseñas de los usuarios del sistema se guardan cifradas en public.usuario con el algoritmo de Django (RNF10).
- El DNI y el teléfono de los conductores son datos personales (RNF13, Ley N.º 29733): la API no los entrega al Personal de Unidad Minera (HU05 CA1.5) y la auditoría no los copia a otras tablas.
- Las tablas propias de Django (sesiones, migraciones y django-axes) se crean en el mismo esquema y sí necesitan DELETE para limpiar sesiones vencidas; el permiso se otorga solo sobre ellas después de la primera migración.
- El respaldo diario con pg_dump y su copia cifrada fuera del servidor se describen en el D06 (ADR-14).

## 12. SCRIPTS SQL E INSTALACIÓN

Los scripts se generan desde una sola definición del esquema (fuentes/esquema.py), la misma que produce este diccionario de datos y los diagramas; así el documento y la base de datos no pueden diferir. Se entregan en la carpeta «Scripts SQL» y se ejecutan en este orden:

| **Script**                        | **Contenido**                                                                                                               | **Se ejecuta como**      |
|-----------------------------------|-----------------------------------------------------------------------------------------------------------------------------|--------------------------|
| 00_esquema_y_roles.sql            | Roles pedidos_propietario y pedidos_app, esquema «pedidos», extensiones unaccent y pg_trgm, zona horaria y ruta de búsqueda | postgres (administrador) |
| 01_tablas_publicas_desarrollo.sql | Tablas public.rol y public.usuario de prueba. Solo para desarrollo: en producción se usan las de la tesis                   | postgres                 |
| 02_tablas.sql                     | 28 tablas con sus columnas, restricciones con nombre, comentarios y 57 claves foráneas                                      | pedidos_propietario      |
| 03_funciones_y_disparadores.sql   | 3 funciones, función de disparador, 8 disparadores y 4 vistas                                                               | pedidos_propietario      |
| 04_indices.sql                    | 87 índices: claves foráneas, únicos y de consulta                                                                           | pedidos_propietario      |
| 05_permisos.sql                   | Permisos de pedidos_app                                                                                                     | pedidos_propietario      |
| 06_datos_iniciales.sql            | Catálogos iniciales de D03 §9.8 y parámetros (RF50)                                                                         | pedidos_propietario      |
| 07_pruebas.sql                    | 23 pruebas automáticas dentro de una transacción que se deshace al final                                                    | pedidos_app              |

Comando de ejemplo para crear la base en desarrollo (el script fuentes/instalar.sh hace todos los pasos):

*psql -d pedidos -v clave_propietario='…' -v clave_app='…' -f 00_esquema_y_roles.sql*

### 12.1. Datos iniciales

| **Catálogo**        | **Registros**                                                                                                        | **Fuente**                                                                                                  |
|---------------------|----------------------------------------------------------------------------------------------------------------------|-------------------------------------------------------------------------------------------------------------|
| Unidades de medida  | 33, en 5 grupos (conteo, empaque, peso, volumen, longitud y superficie)                                              | D03 §9.8                                                                                                    |
| Categorías de ítem  | 10                                                                                                                   | D03 §9.8                                                                                                    |
| Motivos de no envío | 8                                                                                                                    | D03 §9.8                                                                                                    |
| Tipos de equipo     | 6                                                                                                                    | D03 §9.8                                                                                                    |
| Tipos de vehículo   | 4: Camioneta (menor), Volquete (mayor), Camión (mayor), Otro (menor)                                                 | Tipos: D03 §9.8. Clase de cada tipo: Propuesta – pendiente de confirmar por el usuario                      |
| Frentes o áreas     | 4: Campamento, Cocina, Frente de trabajo, Maquinaria                                                                 | Ejemplos de D03 §9.1. Propuesta – pendiente de confirmar por el usuario                                     |
| Parámetros          | Plazo de alerta urgente 30 min, regular 180 min, inactividad de sesión 480 min, 5 intentos fallidos, foto de 1024 KB | Intentos y foto: D03 RNF22, RNF05. Plazos y sesión: Propuesta – pendiente de confirmar por el usuario (D06) |

## 13. PRUEBAS DE LA BASE DE DATOS

Los scripts se instalaron en PostgreSQL 16.15 sobre una base de prueba el 16 de diciembre de 2026. La instalación terminó sin errores y creó 28 tablas, 4 vistas, 57 claves foráneas, 68 restricciones CHECK y 127 índices en total. Luego se ejecutó el script 07 con el usuario de la aplicación; las 23 pruebas resultaron correctas:

| **N.º** | **Caso**                                                                    | **Resultado obtenido**                                               | **Origen**        |
|---------|-----------------------------------------------------------------------------|----------------------------------------------------------------------|-------------------|
| P01     | Dos códigos seguidos son consecutivos y no se repiten                       | PED-2026-00001 y PED-2026-00002                                      | HT02 CA2          |
| P02     | El correlativo se reinicia el 1 de enero según la hora de Lima              | 31/12 23:30 Lima → PED-2026-00003; 01/01 00:10 Lima → PED-2027-00001 | HT02 CA3, RN18    |
| P03     | Las series PED, DES y MAN son independientes                                | DES-2026-00001 y MAN-2026-00001                                      | RN18              |
| P04     | La aplicación no puede modificar la auditoría                               | Rechazado (sin permiso)                                              | HT02 CA4, RNF12   |
| P05     | La aplicación no puede borrar la auditoría                                  | Rechazado (sin permiso)                                              | HT02 CA4, RNF12   |
| P06     | La aplicación no puede borrar pedidos                                       | Rechazado (baja lógica)                                              | RN19              |
| P07     | Reenviar un pedido con el mismo identificador del dispositivo no lo duplica | Rechazado por unicidad                                               | RF08, RNF06       |
| P08     | Pedido urgente sin motivo                                                   | Rechazado                                                            | D03 §9.1          |
| P09     | Fecha necesaria anterior al día de creación                                 | Rechazado                                                            | D03 §9.1          |
| P10     | Ítem con cantidad cero                                                      | Rechazado                                                            | D03 §9.2          |
| P11     | No enviar sin motivo                                                        | Rechazado                                                            | RN09              |
| P12     | «PALA TIPO CUCHARA » y «UTILES» frente a «Pala tipo cuchara» y «Útiles»     | Reconocidos como duplicados                                          | HT01 CA4.3, CA5.2 |
| P13     | Estado del pedido al enviarse, leerse y decidirse un ítem                   | ENVIADO → LEIDO → EN_ATENCION                                        | D03 §8.3          |
| P14     | Pedido con parte de sus ítems despachados                                   | DESPACHO_PARCIAL                                                     | D03 §8.3          |
| P15     | Ejemplo del D03: 5 recibidos, 1 no enviado, 2 postergados                   | RECIBIDO_CON_PENDIENTES                                              | D03 §8.3          |
| P16     | Se anulan los postergados del ejemplo                                       | CERRADO                                                              | D03 §8.3          |
| P17     | Cantidad recibida mayor que la enviada                                      | Rechazado                                                            | RN24              |
| P18     | Fila de carga sin ítem ni equipo, o con ambos                               | Rechazado                                                            | D03 §9.4          |
| P19     | Recepción dañada sin comentario                                             | Rechazado                                                            | RF29              |
| P20     | Segunda orden abierta para el mismo equipo                                  | Rechazado                                                            | RN26              |
| P21     | Orden en taller sin indicar el taller                                       | Rechazado                                                            | RF37              |
| P22     | Nueva falla de un equipo ya reparado                                        | Se crea otra orden                                                   | RN26              |
| P23     | Modificar el historial de un ítem                                           | Rechazado por el disparador                                          | RNF12             |

### 13.1. Pruebas adicionales

- **Concurrencia de códigos**: 40 transacciones simultáneas pidieron un código DES; se obtuvieron 40 códigos distintos y consecutivos, de DES-2026-00001 a DES-2026-00040 (script fuentes/prueba_concurrencia.sh).
- **Auditoría frente al propietario**: el rol pedidos_propietario intentó modificar un registro de la auditoría y el disparador lo rechazó con el mensaje «La tabla pedidos.evento_auditoria es de solo inserción: no admite UPDATE».
- El detalle de las salidas está en el archivo resultado_pruebas_16-12-2026.txt de la carpeta «Scripts SQL».

*Estas pruebas verifican las reglas que protege la base de datos. Las reglas de la capa de servicios (permisos por perfil, transiciones de estado, notificaciones) se probarán con las pruebas automáticas de Django durante los sprints, según el plan de pruebas del proyecto.*

## 14. TRAZABILIDAD CON REQUERIMIENTOS E HISTORIAS DE USUARIO

| **Historia**                                               | **Requerimientos**   | **Tablas, funciones y vistas**                                                                                                                                                        |
|------------------------------------------------------------|----------------------|---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| HU01 Acceder al sistema y administrar usuarios y catálogos | RF01–RF04, RF48–RF50 | public.usuario, public.rol, usuario_perfil, unidad_medida, categoria_item, item_catalogo, motivo_no_envio, frente_area, tipo_equipo, tipo_vehiculo, taller_externo, parametro_sistema |
| HU02 Registrar y gestionar los pedidos                     | RF05–RF13            | pedido, pedido_item, item_catalogo, consulta_item, historial_estado_pedido, contador_correlativo                                                                                      |
| HU03 Recibir y leer los pedidos                            | RF14, RF15           | pedido_lectura, pedido, historial_estado_pedido                                                                                                                                       |
| HU04 Decidir y gestionar la atención de cada ítem          | RF16–RF23            | pedido_item, asignacion_item, consulta_item, historial_estado_item, motivo_no_envio, calcular_estado_pedido, v_pedido_resumen                                                         |
| HU05 Despachar con vehículo, conductor y guía              | RF24–RF28, RF54      | despacho, despacho_detalle, vehiculo, chofer, tipo_vehiculo, v_vehiculo, contador_correlativo                                                                                         |
| HU06 Confirmar la recepción y resolver faltantes           | RF29–RF31            | despacho_detalle (recepción), pedido_item (líneas de división y reposición), historial_estado_item                                                                                    |
| HU07 Seguir los equipos en mantenimiento                   | RF32–RF40            | equipo, tipo_equipo, orden_mantenimiento, historial_estado_orden, taller_externo, v_equipo_ubicacion, v_tiempo_etapa_orden                                                            |
| HU08 Recibir notificaciones y alertas                      | RF41–RF43            | notificacion, suscripcion_push, parametro_sistema                                                                                                                                     |
| HU09 Consultar el historial y la auditoría                 | RF44–RF47            | evento_auditoria, historial_estado_pedido, historial_estado_item, historial_estado_orden                                                                                              |
| HU10 Obtener reportes e indicadores                        | RF51–RF53            | v_pedido_resumen, v_tiempo_etapa_orden, historiales, índices de consulta                                                                                                              |
| HT02 Crear el esquema inicial de la base de datos          | RNF12, RNF17, RNF18  | Todo el esquema; siguiente_correlativo, rechazar_cambio, permisos (pruebas P01–P06, P23)                                                                                              |

*Requerimientos no funcionales atendidos por la base de datos: RNF04 (índices), RNF05 (fotos como archivo, no en la base), RNF06 (uuid_cliente), RNF10 (contraseñas cifradas), RNF12 (solo inserción), RNF13 (datos de conductores), RNF17 (convenciones del sistema de ingresos de mineral) y RNF18 (sin pesaje ni mineral).*

## 15. DECISIONES PENDIENTES DE CONFIRMAR

Los siguientes puntos no constan en los documentos anteriores o dependen de información que aún no se tiene. El diseño ya los contempla y su confirmación no cambia la estructura de las tablas, salvo donde se indica.

| **N.º** | **Punto**                                                                  | **Propuesta**                                                                            | **Alternativa**                                      | **Efecto si cambia**                                                                 |
|---------|----------------------------------------------------------------------------|------------------------------------------------------------------------------------------|------------------------------------------------------|--------------------------------------------------------------------------------------|
| 1       | Estructura real de las tablas usuario y rol de la tesis                    | Usar la copia de la base de la tesis para ajustar los modelos no administrados de Django | —                                                    | Ajustar el script 01 (solo desarrollo) y los modelos; el esquema «pedidos» no cambia |
| 2       | Si el sistema puede crear y editar usuarios en la tabla de la tesis (RF03) | Permitirlo sin cambiar su estructura (INSERT y UPDATE)                                   | Crear los usuarios solo desde el sistema de la tesis | Quitar esos permisos a pedidos_app                                                   |
| 3       | Clase de cada tipo de vehículo                                             | Camioneta y Otro: menor; Volquete y Camión: mayor                                        | La que indique la empresa                            | Solo datos iniciales                                                                 |
| 4       | Frentes o áreas de la unidad minera                                        | Campamento, Cocina, Frente de trabajo, Maquinaria                                        | La lista que entregue la unidad minera               | Solo datos iniciales                                                                 |
| 5       | Plazos de alerta y vencimiento de sesión                                   | 30 min urgente, 180 min regular, 480 min de sesión (D06)                                 | Otros valores (son configurables, RF50)              | Solo datos iniciales                                                                 |
| 6       | Registrar el monto de compra (RF22, deseable)                              | Mantener la columna monto_compra opcional                                                | Quitarla si la Gerencia lo descarta (D03 §13)        | Quitar una columna                                                                   |
| 7       | Proveedor como texto o como catálogo                                       | Texto libre opcional, porque el D03 no pide un catálogo de proveedores                   | Catálogo de proveedores                              | Agregar una tabla y una clave foránea                                                |

## 16. CONCLUSIONES

- La base de datos del sistema tiene 28 tablas en el esquema propio «pedidos», organizadas en seis módulos, y usa las tablas usuario y rol de la tesis sin modificarlas, tal como decidió el D06.
- El modelo cubre todos los datos de la sección 9 del D03, los estados de la sección 8 y las historias HU01 a HU10 y HT02 del D04; la sección 14 muestra la tabla que respalda cada historia.
- El diseño está en tercera forma normal; los únicos datos que se repiten a propósito son el estado del pedido, que se recalcula con una función probada, y los historiales y la auditoría, que no se modifican nunca.
- La propia base de datos impide los errores más costosos: códigos repetidos, pedidos duplicados por la falta de señal, datos obligatorios faltantes, dos órdenes abiertas para un equipo y cambios en la auditoría.
- Los 8 scripts SQL se instalaron y probaron en PostgreSQL 16 con 23 pruebas automáticas y una prueba de concurrencia, todas correctas, por lo que la historia técnica HT02 tiene su base lista para el Sprint 0.
- Quedan 7 puntos por confirmar; ninguno cambia la estructura principal y la mayoría solo afecta los datos iniciales.

## 17. APROBACIÓN

En señal de conformidad con el diseño de la base de datos descrito y con el compromiso de confirmar los puntos pendientes antes del Sprint 1, firman:

- Firma: **Rubén Omonte Veramendi**, Gerente General – CONSMIN E.I.R.L.
- Firma: **Adler Clin Omonte Sánchez**, Responsable del proyecto

Huánuco, 16 de diciembre de 2026.
