# D03 – Especificación de requerimientos (ERS)

> **Aviso (17/12/2026).** Este documento es la copia del expediente firmado y no se edita. Hay decisiones posteriores que mandan sobre él (sistema independiente con usuarios propios y sin correo, RF22 retirado, vehículos en catálogos, decisiones del §13, §15, §17 y §11 cerradas). Detalle por documento en [pendientes](../pendientes.md#documentos-del-expediente-que-necesitan-una-versión-nueva); se consolidarán en una versión nueva.

> Fuente: versión final del expediente técnico (DOCX del 16/12/2026), convertida a Markdown sin cambiar el contenido. Las imágenes están en `img/D03/`. Si este texto y el DOCX difieren, manda el DOCX.

## 1. DATOS GENERALES DEL DOCUMENTO

| **Nombre del proyecto**      | Sistema web de gestión de requerimientos y despachos entre la unidad minera y la oficina administrativa               |
|------------------------------|-----------------------------------------------------------------------------------------------------------------------|
| **Documento**                | Especificación de requerimientos de software (ERS)                                                                    |
| **Empresa**                  | Construcción y Minería E.I.R.L.TDEA – CONSMIN E.I.R.L.TDEA                                                            |
| **Sedes involucradas**       | Oficina administrativa y Concesión Minera                                                                             |
| **Área usuaria**             | Logística y Operaciones                                                                                               |
| **Patrocinador**             | Gerencia General – Rubén Omonte Veramendi                                                                             |
| **Responsable del proyecto** | Adler Clin Omonte Sánchez                                                                                             |
| **Fase del proyecto**        | Análisis (16/11/2026 – 27/11/2026)                                                                                    |
| **Fecha de emisión**         | Viernes 27 de noviembre de 2026                                                                                       |
| **Documentos de referencia** | D01 – Acta de inicio del proyecto; D02 – Diagnóstico del proceso                                                      |
| **Norma de referencia**      | ISO/IEC/IEEE 29148:2018, Ingeniería de sistemas y de software – Procesos del ciclo de vida – Ingeniería de requisitos |
| **Código del documento**     | D03 – Especificación de requerimientos de software · Versión 1.0                                                      |

## 2. INTRODUCCIÓN

### 2.1. Propósito

El presente documento corresponde al entregable D03 del proyecto. Especifica, de forma completa, verificable y trazable, lo que el sistema web de gestión de requerimientos entre la unidad minera y la oficina administrativa debe hacer y las condiciones de calidad que debe cumplir. Constituye el acuerdo entre la empresa y el responsable del proyecto sobre el alcance funcional de la versión 1.0 y es la base para elaborar las historias de usuario (D04), los prototipos (D05), el diseño (D06 a D08) y los casos de prueba (D09).

### 2.2. Alcance del sistema

El sistema permitirá registrar, atender, despachar y recepcionar los pedidos de la unidad minera, así como dar seguimiento a los equipos que se trasladan a mantenimiento, con estados, tiempos y responsables, notificaciones, auditoría completa, historial y reportes. Queda fuera del alcance, conforme al acta de inicio (D01): el pesaje y los ingresos de mineral, el inventario y control de movimientos del almacén, la contabilidad, la facturación y los comprobantes de compra, las aprobaciones por monto, el rastreo satelital, el control de combustible, el mantenimiento de los propios vehículos y las aplicaciones nativas para tiendas de aplicaciones.

### 2.3. Definiciones, siglas y abreviaturas

| **Término**               | **Definición**                                                                                                                                 |
|---------------------------|------------------------------------------------------------------------------------------------------------------------------------------------|
| Requerimiento             | Necesidad de bienes, insumos o servicios que la unidad minera comunica a la oficina administrativa; en el sistema se registra como un pedido   |
| Pedido                    | Conjunto de ítems solicitados por la unidad minera en un mismo registro; lleva el código PED-AAAA-NNNNN                                        |
| Ítem                      | Cada artículo solicitado dentro de un pedido, con su cantidad, unidad de medida y estado propios                                               |
| Ítem tomado               | Ítem que ya tiene una decisión de atención registrada (estado distinto de REGISTRADO)                                                          |
| Línea ligada              | Parte de un ítem que se separa del original por una atención, un despacho o una recepción parcial, o que lo repone; conserva su vínculo con él |
| Solicitante               | Usuario de la unidad minera a cuyo nombre se registra el pedido                                                                                |
| Despacho                  | Traslado de ítems o equipos en un vehículo, hacia la unidad minera o hacia la oficina administrativa; lleva el código DES-AAAA-NNNNN           |
| Guía de despacho          | Documento impreso desde el sistema que acompaña la carga y permite al conductor verificarla                                                    |
| Orden de mantenimiento    | Registro del traslado de un equipo averiado desde su reporte hasta su retorno o baja; lleva el código MAN-AAAA-NNNNN                           |
| Borrador                  | Pedido guardado en el dispositivo del usuario que aún no se ha enviado al servidor                                                             |
| Auditoría                 | Registro permanente de cada operación realizada en el sistema, con su autor, fecha y hora                                                      |
| Personal de Unidad Minera | Perfil de los usuarios que registran pedidos, confirman recepciones y reportan fallas desde la unidad minera                                   |
| Personal de Oficina       | Perfil de los usuarios de la oficina administrativa que atienden, adquieren y despachan                                                        |
| Administrador             | Perfil que gestiona usuarios, catálogos, parámetros y consulta la auditoría y los reportes                                                     |
| RF / RNF / RN             | Requerimiento funcional / requerimiento no funcional / regla de negocio                                                                        |
| MoSCoW                    | Técnica de priorización de requerimientos (aquí: Esencial, Importante y Deseable)                                                              |
| BPMN                      | Business Process Model and Notation, notación para el modelado de procesos                                                                     |
| API                       | Interfaz mediante la cual la aplicación se comunica con el servidor                                                                            |

### 2.4. Referencias

- D01 – Acta de inicio del proyecto, versión 1.0.
- D02 – Diagnóstico del proceso (AS-IS y TO-BE), versión 1.0.
- F01 – Formato de entrevista a usuarios, versión 1.0.
- ISO/IEC/IEEE 29148:2018 – Ingeniería de requisitos.
- ISO/IEC 25010 – Modelo de calidad del producto de software.
- Ley N.º 29733 – Ley de Protección de Datos Personales.
- OMG – Business Process Model and Notation (BPMN) 2.0.

### 2.5. Organización del documento

El numeral 3 describe el sistema en conjunto; el numeral 4 explica cómo se identifican y priorizan los requerimientos; los numerales 5 y 6 especifican los requerimientos funcionales y no funcionales; el numeral 7 reúne las reglas de negocio; el numeral 8 define los estados y sus transiciones; el numeral 9 describe la información que gestiona el sistema; el numeral 10 trata las interfaces externas; los numerales 11 y 12 presentan la trazabilidad y la forma de verificación; y el numeral 13 enumera los aspectos que quedan pendientes de definir.

## 3. DESCRIPCIÓN GENERAL DEL SISTEMA

### 3.1. Perspectiva del producto

El sistema es una aplicación web nueva e independiente que reemplaza las llamadas, los mensajes y las notas manuscritas con que hoy se comunican los requerimientos entre ambas sedes. Se accede desde el navegador del teléfono o de la computadora de cada usuario, funciona con conexión a internet y conserva borradores en el dispositivo cuando la conexión se interrumpe. Tiene una base de datos propia que respeta las convenciones del sistema de ingresos de mineral de la empresa, con el fin de integrarse con él en el futuro; mientras tanto, ambos sistemas operan de forma independiente.

### 3.2. Funciones principales

- Registro de pedidos de la unidad minera, con borradores sin conexión.
- Atención en la oficina: lectura, decisión por ítem, asignación de responsables y gestión de pendientes y no enviados.
- Despacho con vehículo y conductor, y emisión de la guía impresa.
- Recepción ítem por ítem y gestión de faltantes y observaciones.
- Seguimiento de equipos en mantenimiento, con estados, tiempos y responsables.
- Notificaciones push y alertas; auditoría, historial, búsquedas y reportes.
- Administración de usuarios, catálogos y parámetros.

### 3.3. Perfiles de usuario

| **Perfil**                | **Quiénes lo ejercen**                                                 | **Funciones principales**                                                                                                                                                                                                              |
|---------------------------|------------------------------------------------------------------------|----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| Personal de Unidad Minera | Jefe general, jefe operativo y encargado de cocina de la unidad minera | Registrar y consultar los pedidos de la unidad minera, responder consultas, anular antes del despacho, confirmar recepciones, reportar fallas de equipos, registrar su despacho hacia la oficina y recibir equipos                     |
| Personal de Oficina       | Colaboradores de la oficina administrativa (cinco o seis)              | Leer pedidos, decidir por ítem, asignar y ejecutar compras, registrar despachos y guías, atender faltantes, gestionar mantenimiento, registrar vehículos, conductores, equipos y talleres                                              |
| Administrador             | Responsable del proyecto y Gerencia General                            | Gestionar usuarios, catálogos y parámetros; consultar toda la información, la auditoría y los reportes; anular pedidos, ítems y despachos. El registro, la atención, el despacho y la recepción corresponden a los perfiles operativos |
| Conductor (sin acceso)    | Conductores de los vehículos                                           | No usa el sistema; recibe la guía impresa                                                                                                                                                                                              |

### 3.4. Entorno de operación

- Teléfonos Android en la unidad minera (con internet satelital estable durante la jornada) y iPhone en la oficina (con internet de buena calidad); computadoras en la oficina.
- Aplicación web con interfaz en Angular, servicios en Django con Django REST Framework y base de datos PostgreSQL.
- Desarrollo en un entorno local; despliegue en un servidor en la nube de bajo costo al completarse la construcción.
- Impresora en la oficina para emitir la guía de despacho.

### 3.5. Restricciones

- Un solo desarrollador y un plazo total de tres meses (D01).
- Presupuesto de infraestructura reducido: no se usarán servicios de almacenamiento externo de pago ni se almacenarán comprobantes.
- Las notificaciones son push web; no se requiere comunicación en tiempo real tipo chat.
- La base de datos del sistema de ingresos de mineral no se modifica.

### 3.6. Supuestos y dependencias

- La Gerencia General respalda que los pedidos se gestionen exclusivamente a través del sistema una vez implementado.
- Cada usuario dispone de un dispositivo móvil propio y de una cuenta individual.
- Los usuarios clave participan en la validación de los prototipos y de cada incremento.
- El envío de correos de recuperación de contraseña depende de un servicio de correo electrónico.

## 4. CONVENCIONES Y CRITERIOS DE PRIORIZACIÓN

Cada requerimiento funcional se identifica con el código RF y un número correlativo; cada requerimiento no funcional, con RNF; y cada regla de negocio, con RN. Los requerimientos se redactan con el verbo «deberá» y describen una sola capacidad verificable. La columna «Origen» indica el problema del diagnóstico (P1 a P8) o la fuente de la que procede el requerimiento.

La prioridad se asigna con la técnica MoSCoW, adaptada así:

| **Prioridad** | **Equivalencia** | **Significado para la versión 1.0**                                                       |
|---------------|------------------|-------------------------------------------------------------------------------------------|
| Esencial      | Must (M)         | Indispensable; sin él el sistema no cumple su propósito. Se entrega en la versión 1.0     |
| Importante    | Should (S)       | Aporta un valor alto; se incluye en la versión 1.0 y puede reducirse si el plazo lo exige |
| Deseable      | Could (C)        | Conveniente; se atiende solo si el plazo lo permite                                       |

## 5. REQUERIMIENTOS FUNCIONALES

Los requerimientos funcionales se agrupan en diez módulos. Cada módulo se asocia a una épica prevista para el product backlog (D04).

### 5.1. Módulo A. Acceso y usuarios (épica E01)

| **Código** | **Requerimiento**                                                                                                                                                                 | **Prioridad** | **Origen**        |
|------------|-----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|---------------|-------------------|
| RF01       | El sistema deberá permitir iniciar sesión con usuario y contraseña, y mantener la sesión de forma segura.                                                                         | Esencial      | Control de acceso |
| RF02       | El sistema deberá reconocer tres perfiles (Personal de Unidad Minera, Personal de Oficina y Administrador) y mostrar a cada usuario solo las funciones de su perfil.              | Esencial      | Control de acceso |
| RF03       | El sistema deberá permitir al Administrador crear, editar, activar y desactivar usuarios y asignarles un perfil, sin eliminar físicamente ningún usuario.                         | Esencial      | Control de acceso |
| RF04       | El sistema deberá permitir recuperar la contraseña mediante un enlace enviado al correo electrónico del usuario y permitir al Administrador restablecerla sin poder visualizarla. | Esencial      | Control de acceso |

### 5.2. Módulo B. Registro de pedidos (épica E02)

| **Código** | **Requerimiento**                                                                                                                                                                                                                                                                                                                         | **Prioridad** | **Origen**  |
|------------|-------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|---------------|-------------|
| RF05       | El sistema deberá permitir al Personal de Unidad Minera registrar un pedido con tipo (regular, semanal de víveres o urgente), fecha en que se necesita, frente o área, motivo de urgencia y observación general, y asignarle un código único PED-AAAA-NNNNN.                                                                              | Esencial      | P1, P7      |
| RF06       | El sistema deberá permitir registrar en un pedido uno o más ítems, cada uno con descripción, cantidad y unidad de medida obligatorias, y con categoría, finalidad de uso, fotografía, observación y detalles opcionales (marca, medida o especificación, equipo de destino, reemplazo de un artículo malogrado y condición de perecible). | Esencial      | P1, P7      |
| RF07       | El sistema deberá sugerir descripciones del catálogo a medida que el usuario escribe la descripción de un ítem.                                                                                                                                                                                                                           | Importante    | Entrevistas |
| RF08       | El sistema deberá conservar como borrador, en el dispositivo del usuario, el pedido que no pueda enviarse por falta de conexión, y enviarlo automáticamente al restablecerse la conexión (o, si el navegador no permite el envío en segundo plano, al abrir nuevamente la aplicación con conexión), sin generar pedidos duplicados.       | Esencial      | P6          |
| RF09       | El sistema deberá permitir al Personal de Oficina registrar un pedido a nombre del solicitante cuando este llegue por otro canal (llamada telefónica o mensajería instantánea), indicando el canal de origen.                                                                                                                             | Esencial      | P1, P7      |
| RF10       | El sistema deberá permitir al solicitante corregir un ítem mientras esté en estado REGISTRADO y ningún colaborador de la oficina haya leído el pedido; después de la lectura, solo podrá agregar ítems nuevos al pedido, mientras no esté cerrado ni anulado, o anular ítems (RF11).                                                      | Importante    | P7          |
| RF11       | El sistema deberá permitir al solicitante, al usuario que registró el pedido y al Administrador anular, con motivo, un ítem que aún no se haya despachado o que esté FALTANTE, y un pedido completo mientras ninguno de sus ítems se haya despachado.                                                                                     | Esencial      | Entrevistas |
| RF12       | El sistema deberá permitir al Personal de Unidad Minera responder, dentro del mismo pedido, las consultas formuladas por la oficina sobre un ítem.                                                                                                                                                                                        | Esencial      | P1          |
| RF13       | El sistema deberá permitir consultar los pedidos con el estado de cada ítem y su línea de tiempo: el Personal de Unidad Minera, todos los pedidos de la unidad minera; el Personal de Oficina y el Administrador, todos los pedidos.                                                                                                      | Esencial      | P7          |

### 5.3. Módulo C. Atención en la oficina administrativa (épica E03)

| **Código** | **Requerimiento**                                                                                                                                                                                                                                                                                                    | **Prioridad** | **Origen**  |
|------------|----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|---------------|-------------|
| RF14       | El sistema deberá mostrar al Personal de Oficina una bandeja de pendientes con los pedidos nuevos o sin leer, los ítems sin decisión (incluidas las consultas ya respondidas), los ítems en consulta, los postergados cuya fecha llegó y los faltantes por resolver.                                                 | Esencial      | P1, P2      |
| RF15       | El sistema deberá registrar la lectura de cada pedido (quién y cuándo) y mostrarla a todos los usuarios de oficina.                                                                                                                                                                                                  | Esencial      | P2, P3      |
| RF16       | El sistema deberá permitir al Personal de Oficina decidir la atención de cada ítem entre las opciones Comprar, Stock de almacén, Parcial, Reemplazo, Postergar, Consultar y No enviar, exigiendo en cada una el dato obligatorio correspondiente.                                                                    | Esencial      | P1, P3      |
| RF17       | El sistema deberá permitir asignar uno o varios responsables de compra o de separación a un ítem, y reasignarlos registrando quién y cuándo.                                                                                                                                                                         | Esencial      | P3          |
| RF18       | El sistema deberá permitir marcar un ítem como comprado, registrando fecha y hora (automáticas y editables) y, de forma opcional, el proveedor.                                                                                                                                                                      | Esencial      | P7          |
| RF19       | El sistema deberá dividir un ítem atendido de forma parcial en dos líneas ligadas al ítem original, cada una con su propia decisión y estado.                                                                                                                                                                        | Esencial      | P7          |
| RF20       | El sistema deberá permitir marcar un ítem como No enviado con un motivo de una lista y un comentario, mostrarlo en una Bandeja de no enviados y permitir reevaluarlo en cualquier momento, con comentario obligatorio, para devolverlo al estado REGISTRADO; si el pedido estaba cerrado, la reevaluación lo reabre. | Esencial      | P1, P7      |
| RF21       | El sistema deberá permitir postergar un ítem con motivo y fecha prevista, y hacerlo reaparecer en la bandeja de pendientes en esa fecha.                                                                                                                                                                             | Esencial      | P2          |
| RF22       | El sistema deberá permitir registrar el monto de lo comprado en cada ítem.                                                                                                                                                                                                                                           | Deseable      | Entrevistas |
| RF23       | El sistema deberá calcular automáticamente el estado del pedido a partir de los estados de sus ítems, según las reglas del numeral 8.3, y mostrar un resumen de ítems por estado.                                                                                                                                    | Esencial      | P7          |

### 5.4. Módulo D. Despacho y traslado (épica E04)

| **Código** | **Requerimiento**                                                                                                                                                                                                                                                                                                                                                                          | **Prioridad** | **Origen**  |
|------------|--------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|---------------|-------------|
| RF24       | El sistema deberá permitir al Personal de Oficina registrar despachos hacia la unidad minera o hacia la oficina administrativa, y al Personal de Unidad Minera registrar despachos hacia la oficina administrativa, con vehículo, conductor, fecha y hora de salida, ítems o equipos con la cantidad enviada, número de bultos y observación, y asignarles un código único DES-AAAA-NNNNN. | Esencial      | P4          |
| RF25       | El sistema deberá permitir que un despacho incluya parte de un pedido o ítems de varios pedidos, y que un pedido se envíe en varios despachos, incluso en el vehículo que parte de madrugada.                                                                                                                                                                                              | Esencial      | P4          |
| RF26       | El sistema deberá generar la guía de despacho en formato imprimible con código, fecha, hora, vehículo, placa, conductor, lista de ítems con cantidades, pedido de origen, bultos, observaciones y espacios de firma de quien entrega, del conductor y de quien recibe.                                                                                                                     | Esencial      | P4          |
| RF27       | El sistema deberá permitir registrar, en un solo formulario, un vehículo con su conductor habitual (placa, tipo, titularidad, propietario, nombres y apellidos, DNI y teléfono del conductor), tanto desde el catálogo como desde el propio despacho, y cambiar el conductor en un despacho puntual.                                                                                       | Esencial      | P4          |
| RF28       | El sistema deberá permitir consultar el historial de salidas y llegadas de cada vehículo a partir de sus despachos.                                                                                                                                                                                                                                                                        | Importante    | Entrevistas |
| RF54       | El sistema deberá permitir a quien registró un despacho, al Personal de Oficina y al Administrador anularlo, con motivo, mientras no tenga recepciones registradas; al anularlo, sus ítems vuelven a EN_ALMACEN y sus equipos, al estado previo a su inclusión.                                                                                                                            | Esencial      | P4, P7      |

*El RF54 se incorporó al revisar la especificación; conserva su número para no alterar la trazabilidad de los demás requerimientos.*

### 5.5. Módulo E. Recepción y faltantes (épica E05)

| **Código** | **Requerimiento**                                                                                                                                                                                                                                      | **Prioridad** | **Origen** |
|------------|--------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|---------------|------------|
| RF29       | El sistema deberá permitir al Personal de Unidad Minera confirmar la recepción de cada ítem despachado, indicando cantidad recibida, estado (conforme, faltante, dañado o diferente) y comentario, y registrar automáticamente fecha, hora y receptor. | Esencial      | P5         |
| RF30       | El sistema deberá devolver a la oficina como pendiente el ítem marcado como faltante, para una nueva decisión de atención.                                                                                                                             | Esencial      | P5         |
| RF31       | El sistema deberá permitir generar un ítem de reposición ligado al original cuando un ítem se reciba con observación y la unidad minera lo solicite.                                                                                                   | Importante    | P5         |

### 5.6. Módulo F. Mantenimiento de equipos (épica E06)

| **Código** | **Requerimiento**                                                                                                                                                                                                                                              | **Prioridad** | **Origen** |
|------------|----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|---------------|------------|
| RF32       | El sistema deberá permitir al Personal de Unidad Minera reportar la falla de un equipo con falla observada, posible causa, fecha, indicación de si detiene la operación y fotografía opcional, y generar una orden de mantenimiento con código MAN-AAAA-NNNNN. | Esencial      | P8         |
| RF33       | El sistema deberá permitir registrar equipos con tipo, marca, modelo y código interno o serie, y registrar nuevos equipos al momento de reportar la falla.                                                                                                     | Esencial      | P8         |
| RF34       | El sistema deberá gestionar los estados de la orden de mantenimiento (REPORTADO, EN_TRASLADO_A_OFICINA, EN_OFICINA, EN_TALLER, EN_ALMACEN, EN_TRASLADO_A_MINA, EN_OPERACION y DADO_DE_BAJA), registrando en cada cambio fecha, hora, usuario y comentario.     | Esencial      | P8         |
| RF35       | El sistema deberá permitir registrar como responsable del traslado, de la entrega al taller o del recojo tanto a un usuario como a un tercero indicado por su nombre, por encargo de un usuario.                                                               | Esencial      | P8         |
| RF36       | El sistema deberá permitir incluir equipos en los despachos hacia la oficina y hacia la unidad minera, y actualizar automáticamente el estado de la orden correspondiente.                                                                                     | Esencial      | P4, P8     |
| RF37       | El sistema deberá permitir registrar talleres (nombre y teléfono) y asociar un taller a cada orden al pasar al estado EN_TALLER.                                                                                                                               | Esencial      | P8         |
| RF38       | El sistema deberá permitir registrar la baja de un equipo sin reparación posible, con motivo y responsable, y cerrar la orden.                                                                                                                                 | Esencial      | P8         |
| RF39       | El sistema deberá calcular, a partir del historial de estados, el tiempo total fuera de operación y el tiempo de cada etapa (traslado hacia la oficina, espera en la oficina, taller, almacén y traslado hacia la unidad minera).                              | Esencial      | P8         |
| RF40       | El sistema deberá permitir consultar la ubicación y el estado actuales de cada equipo en mantenimiento.                                                                                                                                                        | Esencial      | P8         |

### 5.7. Módulo G. Notificaciones y alertas (épica E07)

| **Código** | **Requerimiento**                                                                                                                                                                                                                                                                                                                                                                                                   | **Prioridad** | **Origen** |
|------------|---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|---------------|------------|
| RF41       | El sistema deberá enviar notificaciones push web a los usuarios de la unidad minera y de la oficina por los eventos relevantes: pedido nuevo o urgente (a todo el personal de oficina), asignación como responsable, consulta de la oficina y su respuesta, decisión de no enviar o postergar, anulación de un ítem con responsables, despacho generado, faltante registrado y cambios en órdenes de mantenimiento. | Esencial      | P1, P2, P3 |
| RF42       | El sistema deberá mantener una bandeja de notificaciones dentro de la aplicación, como respaldo ante dispositivos o navegadores que no reciban notificaciones push.                                                                                                                                                                                                                                                 | Esencial      | P1, P2     |
| RF43       | El sistema deberá alertar a todo el personal de oficina cuando un pedido no haya sido leído, o tenga ítems sin decisión de atención, dentro del plazo configurado para su tipo (urgente o regular).                                                                                                                                                                                                                 | Importante    | P1, P2, P3 |

### 5.8. Módulo H. Auditoría, historial y consulta (épica E08)

| **Código** | **Requerimiento**                                                                                                                                                                                   | **Prioridad** | **Origen** |
|------------|-----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|---------------|------------|
| RF44       | El sistema deberá registrar en una auditoría de solo inserción cada operación de creación, modificación, cambio de estado o anulación, con usuario, fecha, hora y los valores anterior y posterior. | Esencial      | P7         |
| RF45       | El sistema deberá mostrar en cada pedido, ítem y orden de mantenimiento una línea de tiempo con cada cambio de estado, su fecha y hora, su responsable y su comentario.                             | Esencial      | P7         |
| RF46       | El sistema deberá permitir buscar y filtrar pedidos, despachos y órdenes por código, fecha, solicitante, estado, descripción de ítem y vehículo.                                                    | Importante    | P7         |
| RF47       | El sistema deberá permitir al Administrador consultar la auditoría con filtros por usuario, fecha y tipo de operación.                                                                              | Esencial      | P7         |

### 5.9. Módulo I. Catálogos y parámetros (épica E01)

| **Código** | **Requerimiento**                                                                                                                                                                                                          | **Prioridad** | **Origen**  |
|------------|----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|---------------|-------------|
| RF48       | El sistema deberá permitir al Administrador gestionar los catálogos de unidades de medida, categorías, motivos de No enviar, frentes o áreas, tipos de equipo, tipos de vehículo y talleres.                               | Esencial      | Entrevistas |
| RF49       | El sistema deberá incorporar al catálogo de ítems las descripciones nuevas que los usuarios registren, de modo que el catálogo crezca con el uso.                                                                          | Importante    | Entrevistas |
| RF50       | El sistema deberá permitir al Administrador configurar los parámetros de operación, entre ellos los plazos de las alertas por pedidos no leídos o con ítems sin decisión, diferenciados para pedidos urgentes y regulares. | Importante    | P2          |

### 5.10. Módulo J. Reportes (épica E09)

| **Código** | **Requerimiento**                                                                                                                                                                | **Prioridad** | **Origen** |
|------------|----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|---------------|------------|
| RF51       | El sistema deberá emitir reportes de pedidos por estado, tiempos de lectura y de atención, faltantes por despacho, despachos por vehículo y tiempos de equipos en mantenimiento. | Importante    | P7         |
| RF52       | El sistema deberá calcular los indicadores de seguimiento I1 a I7 definidos en el diagnóstico del proceso (D02).                                                                 | Importante    | P7         |
| RF53       | El sistema deberá permitir exportar a Excel los resultados de los reportes y de las búsquedas.                                                                                   | Importante    | P7         |

## 6. REQUERIMIENTOS NO FUNCIONALES

Los requerimientos no funcionales se clasifican según las características de calidad de la norma ISO/IEC 25010. El RNF22 se incorporó al revisar la especificación y, como el RF54, conserva su número para no alterar la trazabilidad.

### 6.1. Usabilidad

| **Código** | **Requerimiento**                                                                                                                                                                                   | **Fuente o criterio**                                                                     |
|------------|-----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|-------------------------------------------------------------------------------------------|
| RNF01      | El registro de un pedido de cinco ítems deberá poder completarse en menos de tres minutos por un usuario con capacitación básica.                                                                   | Se medirá con usuarios de la unidad minera sobre los prototipos (D05) y sobre el sistema. |
| RNF02      | La interfaz deberá ser sencilla y estar en español, con un máximo de tres datos obligatorios por ítem y controles táctiles de al menos 44 × 44 píxeles, para su uso cómodo desde un teléfono móvil. | Heurísticas de usabilidad de Nielsen; guías de interfaz de Apple y Google.                |
| RNF03      | Las pantallas principales de cada perfil deberán validarse con prototipos antes de su construcción.                                                                                                 | Revisión con el patrocinador y los usuarios clave.                                        |

### 6.2. Rendimiento y eficiencia

| **Código** | **Requerimiento**                                                                                                                                                                                         | **Fuente o criterio**                                   |
|------------|-----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|---------------------------------------------------------|
| RNF04      | El 95 % de las consultas de listados (páginas de hasta 20 registros) deberá responder en menos de tres segundos con la conexión satelital de la unidad minera.                                            | Objetivo de diseño; se mide con pruebas de rendimiento. |
| RNF05      | La aplicación deberá minimizar el volumen de datos transferido: paginación de listados, imágenes comprimidas en el dispositivo antes de su envío (hasta 1 MB por imagen) y respuestas de la API acotadas. | Conexión satelital compartida.                          |

### 6.3. Fiabilidad y disponibilidad

| **Código** | **Requerimiento**                                                                                                                                                                                                                             | **Fuente o criterio**                    |
|------------|-----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|------------------------------------------|
| RNF06      | Ningún pedido registrado, incluso sin conexión, deberá perderse ni duplicarse; cada pedido llevará un identificador único generado en el dispositivo.                                                                                         | Problema P6.                             |
| RNF07      | El sistema deberá disponer de copias de respaldo diarias de la base de datos, con prueba periódica de restauración.                                                                                                                           | Riesgo de pérdida de datos (D01).        |
| RNF08      | El sistema deberá estar disponible las 24 horas, todos los días, con una disponibilidad mensual no menor de 99 %, incluidos los horarios de madrugada en que se atienden pedidos urgentes; el servicio no deberá suspenderse por inactividad. | Decisión de no establecer hora de corte. |

### 6.4. Seguridad

| **Código** | **Requerimiento**                                                                                                                                                               | **Fuente o criterio**     |
|------------|---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|---------------------------|
| RNF09      | Toda comunicación entre la aplicación y el servidor deberá realizarse mediante HTTPS.                                                                                           | Buenas prácticas.         |
| RNF10      | Las contraseñas deberán almacenarse cifradas con un algoritmo de resumen seguro, nunca en texto plano.                                                                          | Buenas prácticas.         |
| RNF11      | El acceso a cada función deberá controlarse por perfil en el servidor, no solo en la interfaz.                                                                                  | Control de acceso.        |
| RNF12      | La auditoría deberá ser de solo inserción: ningún usuario, incluido el Administrador, podrá modificarla ni eliminarla.                                                          | Problema P7.              |
| RNF13      | Los datos personales de los conductores deberán tratarse conforme a la Ley N.º 29733, Ley de Protección de Datos Personales, y ser accesibles solo al personal autorizado.      | Normativa vigente.        |
| RNF22      | La sesión deberá vencer tras un periodo de inactividad configurable, y la cuenta deberá bloquearse temporalmente tras cinco intentos fallidos consecutivos de inicio de sesión. | Buenas prácticas (OWASP). |

### 6.5. Compatibilidad y portabilidad

| **Código** | **Requerimiento**                                                                                                                                                              | **Fuente o criterio**           |
|------------|--------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|---------------------------------|
| RNF14      | La aplicación deberá funcionar en Chrome para Android, Safari para iPhone y en navegadores de escritorio, con diseño adaptable al tamaño de pantalla.                          | Dispositivos de los usuarios.   |
| RNF15      | En iPhone, las notificaciones push requerirán que la aplicación se agregue a la pantalla de inicio; el sistema deberá guiar al usuario en ese paso.                            | Limitación de la plataforma.    |
| RNF16      | El sistema deberá poder ejecutarse en un entorno local durante el desarrollo y desplegarse en un servidor en la nube al completarse la construcción, sin cambios en el código. | Restricción del proyecto (D01). |

### 6.6. Interoperabilidad

| **Código** | **Requerimiento**                                                                                                                                                                                                                                                                                                     | **Fuente o criterio** |
|------------|-----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|-----------------------|
| RNF17      | La base de datos deberá ser independiente y seguir las convenciones del sistema de ingresos de mineral de la empresa (nombres en español, códigos con reinicio anual, baja lógica y auditoría por operación), de modo que ambos sistemas puedan integrarse en el futuro sin modificar las tablas existentes de aquel. | Decisión de diseño.   |
| RNF18      | El sistema no deberá gestionar pesaje, tara ni ingresos de mineral.                                                                                                                                                                                                                                                   | Alcance (D01).        |

### 6.7. Mantenibilidad

| **Código** | **Requerimiento**                                                                                                                                                                                                                | **Fuente o criterio**         |
|------------|----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|-------------------------------|
| RNF19      | El código deberá organizarse en capas (modelos, repositorios, servicios, serializadores y vistas), aplicar principios SOLID y patrones de diseño, y estar cubierto por pruebas automáticas en las reglas de negocio principales. | Pautas técnicas del proyecto. |
| RNF20      | Todo cambio deberá registrarse en el control de versiones Git con mensajes convencionales, y todo error deberá registrarse como incidente con su resolución.                                                                     | Entregables D10 y D11.        |
| RNF21      | La API deberá documentarse con la especificación OpenAPI.                                                                                                                                                                        | Entregable D13.               |

## 7. REGLAS DE NEGOCIO

Las reglas siguientes provienen de las entrevistas y del análisis del proceso; el sistema debe hacerlas cumplir.

| **Código** | **Regla**                                                                                                                                                                                                                                                                   | **Fuente**                                    |
|------------|-----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|-----------------------------------------------|
| RN01       | La decisión de atención se toma por ítem, no por pedido; en un mismo pedido unos ítems pueden salir de almacén, otros comprarse, otros no enviarse y otros postergarse.                                                                                                     | D02, numeral 9.2                              |
| RN02       | El estado del pedido es calculado por el sistema a partir de los estados de sus ítems; solo puede modificarse manualmente para anularlo.                                                                                                                                    | D02, numeral 10.2                             |
| RN03       | Cualquier colaborador de la oficina puede leer, tomar, asignar y decidir un pedido; no existe responsable fijo ni horario de corte, y los pedidos urgentes se atienden a cualquier hora.                                                                                    | Entrevistas                                   |
| RN04       | Las compras no requieren aprobación previa ni están sujetas a un límite de monto.                                                                                                                                                                                           | D02, numeral 5                                |
| RN05       | Un ítem puede tener uno o varios responsables de compra o de separación, y puede reasignarse en cualquier momento dejando constancia.                                                                                                                                       | Entrevistas                                   |
| RN06       | En una atención parcial, el ítem se divide en dos líneas ligadas al ítem original; cada línea sigue su propio camino.                                                                                                                                                       | Análisis de estados                           |
| RN07       | El reemplazo no es un estado: es una marca sobre un ítem POR_COMPRAR o EN_ALMACEN con la descripción del artículo sustituto, visible para la unidad minera antes de la llegada.                                                                                             | Análisis de estados                           |
| RN08       | Un ítem NO_ENVIADO siempre lleva motivo, permanece visible en el historial y en la Bandeja de no enviados, y puede reevaluarse en cualquier momento con comentario obligatorio; si el pedido estaba cerrado, la reevaluación lo reabre y su estado se recalcula.            | Análisis de estados                           |
| RN09       | Los motivos de No enviar son: mal pedido, no necesario, no viable por decisión estratégica, sin existencia en el mercado, ya enviado, pedido duplicado, ya existe en la unidad minera y otro (con comentario).                                                              | Validación con la empresa                     |
| RN10       | Un ítem POSTERGADO reaparece en la bandeja de pendientes de la oficina en la fecha prevista.                                                                                                                                                                                | Análisis de estados                           |
| RN11       | Pueden anular un ítem el solicitante, el usuario que registró el pedido o el Administrador, mientras el ítem no se haya despachado o esté FALTANTE; un pedido completo solo se anula si ninguno de sus ítems se ha despachado. Lo que ya llegó se registra en la recepción. | D02, numeral 10.1                             |
| RN12       | Un ítem recibido con observación puede generar un ítem de reposición ligado al original.                                                                                                                                                                                    | Análisis de estados                           |
| RN13       | La guía impresa sirve al conductor para conocer y verificar la carga; la conformidad de recepción la da el personal de la unidad minera en el sistema.                                                                                                                      | Validación con la empresa                     |
| RN14       | El conductor no tiene cuenta en el sistema; sus datos se registran junto al vehículo, y cualquier usuario de oficina puede registrar un vehículo nuevo.                                                                                                                     | Entrevistas                                   |
| RN15       | Los vehículos menores son camionetas y los mayores, volquetes; el catálogo de vehículos se usa solo como medio de transporte. Un volquete que se dirige a la unidad minera con ítems de pedidos constituye un despacho más.                                                 | Decisión de diseño                            |
| RN16       | Un equipo puede ser trasladado, entregado al taller o recogido por cualquier persona, incluso por un tercero por encargo de un usuario; el sistema registra el nombre del responsable.                                                                                      | Entrevistas                                   |
| RN17       | El taller externo no proporciona información técnica; el sistema registra únicamente estados, tiempos y responsables.                                                                                                                                                       | Entrevistas                                   |
| RN18       | Los códigos PED, DES y MAN tienen el formato PREFIJO-AAAA-NNNNN y su numeración se reinicia cada año.                                                                                                                                                                       | Convención del sistema de ingresos de mineral |
| RN19       | Ningún registro se elimina físicamente; toda baja es lógica y queda en la auditoría.                                                                                                                                                                                        | Entrevistas                                   |
| RN20       | El personal de oficina puede registrar un pedido a nombre del solicitante cuando este llegue por otro canal, indicando el canal de origen; el pedido así registrado se considera leído por quien lo registró.                                                               | Entrevistas                                   |
| RN21       | Los usuarios del perfil Personal de Unidad Minera pueden registrar pedidos de cualquier tipo; por disposición interna, el encargado de cocina solicita únicamente insumos de cocina.                                                                                        | Entrevistas                                   |
| RN22       | Si dos usuarios modifican al mismo tiempo el mismo ítem, pedido, despacho u orden, prevalece la primera operación registrada; la segunda se rechaza y se pide al usuario actualizar la información antes de volver a intentarlo.                                            | Decisión de diseño (RN03)                     |
| RN23       | Si en un despacho se indica para un ítem una cantidad menor que la de su línea, el sistema divide la línea: la parte enviada pasa a DESPACHADO y el saldo permanece EN_ALMACEN, ligado al ítem original.                                                                    | Análisis de estados                           |
| RN24       | Si la cantidad recibida de un ítem es menor que la despachada, el sistema divide la línea: lo recibido queda RECIBIDO (o RECIBIDO_CON_OBSERVACION) y la diferencia pasa a FALTANTE; no se admite una cantidad recibida mayor que la despachada.                             | Análisis de estados                           |
| RN25       | El Personal de Oficina puede revertir una decisión de atención (POR_COMPRAR, EN_ALMACEN o POSTERGADO) y devolver el ítem a REGISTRADO, con comentario obligatorio; la decisión anterior queda en el historial.                                                              | Decisión de diseño                            |
| RN26       | Un equipo no puede tener más de una orden de mantenimiento abierta; una nueva falla de un equipo ya reparado genera una orden nueva, y el historial del equipo reúne todas sus órdenes. Un equipo dado de baja no admite nuevas órdenes.                                    | Análisis de estados                           |

## 8. ESTADOS Y TRANSICIONES

Los estados del ítem, del pedido y del equipo en mantenimiento se describen en los numerales 10.1 a 10.3 del diagnóstico del proceso (D02). A continuación se especifican las transiciones permitidas, el cálculo del estado del pedido y los estados del despacho; cualquier otra transición está prohibida. Toda transición registra fecha, hora, usuario y comentario en el historial.

### 8.1. Transiciones del ítem

| **Estado de origen**                                                    | **Estado de destino**                | **Evento**                                           | **Quién la realiza**                                            |
|-------------------------------------------------------------------------|--------------------------------------|------------------------------------------------------|-----------------------------------------------------------------|
| REGISTRADO                                                              | EN_CONSULTA                          | Consultar                                            | Personal de Oficina                                             |
| EN_CONSULTA                                                             | REGISTRADO                           | La unidad minera responde                            | Personal de Unidad Minera                                       |
| REGISTRADO                                                              | POR_COMPRAR                          | Comprar                                              | Personal de Oficina                                             |
| REGISTRADO                                                              | EN_ALMACEN                           | Stock de almacén                                     | Personal de Oficina                                             |
| REGISTRADO                                                              | POSTERGADO                           | Postergar                                            | Personal de Oficina                                             |
| REGISTRADO                                                              | NO_ENVIADO                           | No enviar                                            | Personal de Oficina                                             |
| POSTERGADO                                                              | REGISTRADO                           | Llega la fecha prevista                              | Sistema                                                         |
| NO_ENVIADO                                                              | REGISTRADO                           | Reevaluar                                            | Personal de Oficina                                             |
| REGISTRADO                                                              | Dos líneas, cada una con su decisión | Parcial (RN06)                                       | Personal de Oficina                                             |
| POR_COMPRAR                                                             | EN_ALMACEN                           | Marcar como comprado                                 | Personal de Oficina                                             |
| POR_COMPRAR                                                             | POSTERGADO                           | No se consiguió hoy                                  | Personal de Oficina                                             |
| POR_COMPRAR                                                             | NO_ENVIADO                           | No se consigue                                       | Personal de Oficina                                             |
| POR_COMPRAR, EN_ALMACEN o POSTERGADO                                    | REGISTRADO                           | Revertir la decisión (RN25)                          | Personal de Oficina                                             |
| EN_ALMACEN                                                              | DESPACHADO                           | Incluir en un despacho hacia la unidad minera (RN23) | Personal de Oficina                                             |
| DESPACHADO                                                              | EN_ALMACEN                           | Anulación del despacho (RF54)                        | Quien registró el despacho, Personal de Oficina o Administrador |
| DESPACHADO                                                              | RECIBIDO                             | Recepción conforme                                   | Personal de Unidad Minera                                       |
| DESPACHADO                                                              | RECIBIDO_CON_OBSERVACION             | Recepción dañada o diferente                         | Personal de Unidad Minera                                       |
| DESPACHADO                                                              | FALTANTE                             | No llegó o llegó incompleto (RN24)                   | Personal de Unidad Minera                                       |
| FALTANTE                                                                | REGISTRADO                           | Se decide de nuevo                                   | Personal de Oficina                                             |
| REGISTRADO, EN_CONSULTA, POR_COMPRAR, EN_ALMACEN, POSTERGADO o FALTANTE | ANULADO                              | Anular el ítem (RN11)                                | Solicitante, quien registró el pedido o Administrador           |

*Los estados finales son RECIBIDO, RECIBIDO_CON_OBSERVACION, NO_ENVIADO (reevaluable en cualquier momento, RN08) y ANULADO. La decisión Reemplazo no cambia el estado: es una marca sobre un ítem POR_COMPRAR o EN_ALMACEN (RN07).*

### 8.2. Transiciones de la orden de mantenimiento

| **Estado de origen**  | **Estado de destino** | **Evento**                                                                | **Quién la realiza**                                            |
|-----------------------|-----------------------|---------------------------------------------------------------------------|-----------------------------------------------------------------|
| (inicio)              | REPORTADO             | Reporte de la falla                                                       | Personal de Unidad Minera                                       |
| REPORTADO             | EN_OPERACION          | Falla resuelta en la unidad minera, sin traslado (comentario obligatorio) | Personal de Unidad Minera                                       |
| REPORTADO             | EN_TRASLADO_A_OFICINA | Despacho hacia la oficina                                                 | Personal de Oficina o de Unidad Minera                          |
| EN_TRASLADO_A_OFICINA | EN_OFICINA            | Recepción del equipo                                                      | Personal de Oficina                                             |
| EN_TRASLADO_A_OFICINA | REPORTADO             | Anulación del despacho (RF54)                                             | Quien registró el despacho, Personal de Oficina o Administrador |
| EN_OFICINA            | EN_TALLER             | Entrega al taller                                                         | Personal de Oficina                                             |
| EN_OFICINA            | EN_ALMACEN            | No requiere taller (comentario obligatorio)                               | Personal de Oficina                                             |
| EN_OFICINA            | DADO_DE_BAJA          | Baja sin pasar por el taller                                              | Personal de Oficina                                             |
| EN_TALLER             | EN_ALMACEN            | Recojo del equipo reparado                                                | Personal de Oficina                                             |
| EN_TALLER             | DADO_DE_BAJA          | Equipo sin reparación posible                                             | Personal de Oficina                                             |
| EN_ALMACEN            | EN_TRASLADO_A_MINA    | Despacho hacia la unidad minera                                           | Personal de Oficina                                             |
| EN_TRASLADO_A_MINA    | EN_ALMACEN            | Anulación del despacho (RF54)                                             | Personal de Oficina o Administrador                             |
| EN_TRASLADO_A_MINA    | EN_OPERACION          | Recepción del equipo                                                      | Personal de Unidad Minera                                       |

*Los estados finales son EN_OPERACION y DADO_DE_BAJA. Quien lleva o recoge el equipo puede ser un usuario o un tercero por encargo; el sistema registra su nombre. Un equipo solo puede tener una orden abierta (RN26).*

### 8.3. Cálculo del estado del pedido

El estado del pedido no se registra a mano (RN02): el sistema lo recalcula cada vez que cambia la lectura del pedido o el estado de uno de sus ítems, y le asigna el primer estado cuya condición se cumple, en el orden siguiente; salvo en la condición 1, los ítems ANULADO no se consideran:

| **Orden** | **Estado**              | **Condición**                                                                                                                            |
|-----------|-------------------------|------------------------------------------------------------------------------------------------------------------------------------------|
| 1         | ANULADO                 | El pedido fue anulado (RN11) o todos sus ítems están ANULADO.                                                                            |
| 2         | CERRADO                 | Todos los ítems no anulados están en estado final: RECIBIDO, RECIBIDO_CON_OBSERVACION (sin reposición pendiente) o NO_ENVIADO.           |
| 3         | RECIBIDO_CON_PENDIENTES | Se registró al menos una recepción de sus ítems y quedan ítems sin estado final (faltantes, reposiciones, reevaluados o aún por enviar). |
| 4         | DESPACHADO              | No hay recepciones registradas y todos los ítems sin estado final están DESPACHADO.                                                      |
| 5         | DESPACHO_PARCIAL        | No hay recepciones registradas, al menos un ítem está DESPACHADO y otros siguen en la oficina.                                           |
| 6         | EN_ATENCION             | Al menos un ítem tiene una decisión de atención (estado distinto de REGISTRADO) y ninguno se ha despachado.                              |
| 7         | LEIDO                   | Un colaborador de la oficina leyó el pedido y todos sus ítems están REGISTRADO.                                                          |
| 8         | ENVIADO                 | El pedido llegó al servidor y nadie de la oficina lo ha leído.                                                                           |

*El estado BORRADOR existe solo en el dispositivo del usuario; al llegar al servidor, el pedido inicia en ENVIADO. Por ejemplo, un pedido de 8 ítems con 5 recibidos, 1 no enviado y 2 postergados se encuentra en RECIBIDO_CON_PENDIENTES.*

### 8.4. Estados del despacho

| **Estado**  | **Descripción**                                                                                                                |
|-------------|--------------------------------------------------------------------------------------------------------------------------------|
| EN_TRANSITO | Estado inicial al registrarse; la carga está en camino. Su fecha y hora de salida pueden ajustarse hasta la primera recepción  |
| RECIBIDO    | Todos sus ítems y equipos tienen recepción registrada en la sede de destino; la fecha de llegada es la de su primera recepción |
| ANULADO     | Anulado con motivo antes de cualquier recepción (RF54); conserva su código, que no se reutiliza                                |

## 9. INFORMACIÓN QUE GESTIONA EL SISTEMA

Se describen los datos que el sistema debe capturar. Su estructura definitiva se establece en el diseño de la base de datos (D07). La columna «Obligatorio» indica si el usuario debe completar el dato.

### 9.1. Cabecera del pedido (la registra el Personal de Unidad Minera)

| **Dato**                 | **Obligatorio**      | **Observación**                                                                                                       |
|--------------------------|----------------------|-----------------------------------------------------------------------------------------------------------------------|
| Código                   | Automático           | PED-AAAA-NNNNN                                                                                                        |
| Solicitante              | Automático           | Usuario conectado, o el solicitante indicado cuando lo registra la oficina                                            |
| Fecha y hora de creación | Automático           | Hora del dispositivo; se guarda además la hora del servidor al recibirlo                                              |
| Canal de origen          | Automático o elegido | «Sistema» si lo registra la unidad minera; llamada telefónica o mensajería instantánea, elegido por la oficina (RF09) |
| Tipo de pedido           | Sí                   | Regular, semanal de víveres o urgente                                                                                 |
| Fecha en que se necesita | Sí                   | Por defecto, el día siguiente; no puede ser anterior a la fecha actual                                                |
| Frente o área            | No                   | Campamento, cocina, frente de trabajo, maquinaria, etc.                                                               |
| Motivo de urgencia       | Si es urgente        | Texto corto                                                                                                           |
| Observación general      | No                   |                                                                                                                       |

### 9.2. Ítem del pedido

| **Dato**                    | **Obligatorio** | **Observación**                          |
|-----------------------------|-----------------|------------------------------------------|
| Descripción                 | Sí              | Con sugerencias del catálogo             |
| Cantidad                    | Sí              | Mayor que cero; admite decimales         |
| Unidad de medida            | Sí              | Del catálogo de unidades                 |
| Categoría                   | No              | Del catálogo de categorías               |
| Para qué se usa             | No              | Ayuda a elegir un reemplazo              |
| Fotografía                  | No              | Útil en herramientas y repuestos         |
| Marca preferida             | No              |                                          |
| Medida o especificación     | No              | Por ejemplo, 1/2", 15W40, talla 42       |
| Equipo o máquina de destino | No              | Repuestos, lubricantes y herramientas    |
| Reemplaza a uno malogrado   | No              | Sí o no                                  |
| Perecible                   | No              | Sí o no; prioriza el traslado de víveres |
| Observación                 | No              |                                          |

### 9.3. Atención del ítem (la completa el Personal de Oficina)

| **Dato**                    | **Cuándo**                 | **Observación**                                                                 |
|-----------------------------|----------------------------|---------------------------------------------------------------------------------|
| Decisión de atención        | Siempre                    | Comprar, Stock de almacén, Parcial, Reemplazo, Postergar, Consultar o No enviar |
| Responsable(s)              | Comprar o Stock de almacén | Uno o varios usuarios de oficina                                                |
| Cantidad atendida           | Parcial                    | El saldo queda en otra línea                                                    |
| Descripción del reemplazo   | Reemplazo                  | Visible para la unidad minera                                                   |
| Motivo de no envío          | No enviar                  | De la lista de motivos (RN09), más comentario                                   |
| Motivo de postergación      | Postergar                  | Texto breve                                                                     |
| Fecha prevista              | Postergar                  |                                                                                 |
| Pregunta a la unidad minera | Consultar                  | La respuesta queda en el pedido                                                 |
| Fecha y hora de compra      | Al marcar comprado         | Automática y editable                                                           |
| Proveedor                   | Opcional                   | Texto o catálogo que crece                                                      |
| Monto                       | Opcional (deseable)        | Sujeto a decisión (numeral 13)                                                  |

### 9.4. Despacho

| **Dato**                  | **Obligatorio** | **Observación**                                                |
|---------------------------|-----------------|----------------------------------------------------------------|
| Código de guía            | Automático      | DES-AAAA-NNNNN                                                 |
| Sentido                   | Sí              | Hacia la unidad minera o hacia la oficina administrativa       |
| Vehículo                  | Sí              | Del catálogo; al elegirlo se completa el conductor habitual    |
| Conductor                 | Sí              | Proviene del vehículo; puede cambiarse en un despacho puntual  |
| Fecha y hora de salida    | Sí              | Prevista; puede ajustarse hasta la primera recepción           |
| Ítems y equipos que lleva | Sí              | Con la cantidad enviada; un despacho sin carga solo con motivo |
| Número de bultos          | No              | Ayuda a verificar la carga                                     |
| Observación               | No              |                                                                |
| Registrado por            | Automático      |                                                                |
| Estado                    | Automático      | EN_TRANSITO, RECIBIDO o ANULADO (numeral 8.4)                  |

### 9.5. Vehículo y conductor habitual

| **Dato**                       | **Obligatorio** | **Observación**                    |
|--------------------------------|-----------------|------------------------------------|
| Placa                          | Sí              | Única                              |
| Tipo                           | Sí              | Camioneta, volquete, camión u otro |
| Clase                          | Automático      | Menor o mayor, según el tipo       |
| Titularidad                    | Sí              | Propio, alquilado o de terceros    |
| Propietario o empresa          | Si no es propio |                                    |
| Conductor: nombres y apellidos | Sí              |                                    |
| Conductor: DNI                 | No              | Dato personal protegido (RNF13)    |
| Conductor: teléfono            | No              | Dato personal protegido (RNF13)    |
| Observación                    | No              | Marca, color, capacidad, etc.      |

### 9.6. Recepción (la registra el Personal de Unidad Minera)

Por cada ítem: cantidad recibida, estado (conforme, faltante, dañado o diferente) y comentario, obligatorio si está dañado o es diferente. Son automáticos la fecha y hora de llegada y el usuario que recibe. Si todo llegó conforme, la recepción del despacho completo puede confirmarse en una sola acción; si la cantidad recibida es menor que la despachada, se aplica la RN24.

### 9.7. Orden de mantenimiento y equipo

| **Dato**                  | **Obligatorio**      | **Observación**                                                                                       |
|---------------------------|----------------------|-------------------------------------------------------------------------------------------------------|
| Código                    | Automático           | MAN-AAAA-NNNNN                                                                                        |
| Equipo                    | Sí                   | Del catálogo, o nuevo con tipo, marca, modelo y código interno o serie (estos dos últimos opcionales) |
| Falla observada           | Sí                   | Qué ocurrió                                                                                           |
| Posible causa             | No                   | Por ejemplo, funcionamiento sin agua                                                                  |
| Fecha de la falla         | Sí                   |                                                                                                       |
| Detiene la operación      | Sí                   | Sí o no, para priorizar                                                                               |
| Fotografía                | No                   |                                                                                                       |
| Taller                    | Al pasar a EN_TALLER | Nombre y teléfono, del catálogo                                                                       |
| Responsable de cada etapa | Sí                   | Usuario, o tercero indicado por nombre por encargo de un usuario                                      |
| Comentario al recoger     | No                   |                                                                                                       |
| Costo                     | No                   | Sujeto a decisión (numeral 13)                                                                        |

*El sistema calcula, a partir del historial de estados, el tiempo total fuera de operación y el tiempo de cada etapa.*

### 9.8. Catálogos iniciales

| **Catálogo**            | **Valores iniciales (el Administrador puede ampliarlos)**                                                                                                                                                                                                                                                                      |
|-------------------------|--------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| Unidades de medida      | Conteo: unidad, par, juego, kit, docena, decena, centena, ciento, millar. Empaque: caja, paquete, bolsa, saco, atado, frasco, lata, botella, bidón, balde, cilindro. Peso: gramo, kilogramo, arroba, quintal, tonelada. Volumen: mililitro, litro, galón. Longitud y superficie: metro, rollo, plancha, pliego, metro cuadrado |
| Categorías (opcionales) | Víveres e insumos de cocina; herramientas; repuestos; equipos de protección personal; combustibles y lubricantes; materiales de construcción y operación; limpieza y aseo; útiles; botiquín; otros                                                                                                                             |
| Motivos de No enviar    | Mal pedido; no necesario; no viable por decisión estratégica; sin existencia en el mercado; ya enviado; pedido duplicado; ya existe en la unidad minera; otro                                                                                                                                                                  |
| Tipos de equipo         | Bomba, compresora, motor, máquina eléctrica, generador, otro                                                                                                                                                                                                                                                                   |
| Tipos de vehículo       | Camioneta, volquete, camión, otro                                                                                                                                                                                                                                                                                              |

## 10. INTERFACES EXTERNAS

| **Tipo**                       | **Descripción**                                                                                                                                  |
|--------------------------------|--------------------------------------------------------------------------------------------------------------------------------------------------|
| Interfaz de usuario            | Aplicación web adaptable a teléfonos y computadoras, en español, con un diseño sencillo validado mediante prototipos (D05)                       |
| Interfaz de hardware           | Teléfonos Android e iPhone, computadoras y una impresora para la guía de despacho                                                                |
| Interfaz de software           | Navegadores web actuales; servicio de correo electrónico para la recuperación de contraseñas; servicio de notificaciones push de los navegadores |
| Interfaz de comunicaciones     | HTTPS sobre internet satelital en la unidad minera e internet de la oficina; API REST entre la aplicación y el servidor                          |
| Sistema de ingresos de mineral | Sin interfaz en la versión 1.0; se prevé una integración futura mediante la compatibilidad de convenciones indicada en el RNF17                  |

## 11. TRAZABILIDAD

### 11.1. De los problemas identificados a los requerimientos

| **Problema (D02)** | **Descripción**                                        | **Requerimientos que lo atienden**                                                                   |
|--------------------|--------------------------------------------------------|------------------------------------------------------------------------------------------------------|
| P1                 | Requerimientos olvidados o que nadie asume             | RF05, RF06, RF09, RF12, RF14, RF16, RF20, RF41, RF42, RF43                                           |
| P2                 | Lectura tardía de los requerimientos                   | RF14, RF15, RF21, RF41, RF42, RF43, RF50                                                             |
| P3                 | Ausencia de un responsable asignado                    | RF15, RF16, RF17, RF41, RF43                                                                         |
| P4                 | Despacho sin trazabilidad (guía manuscrita incompleta) | RF24, RF25, RF26, RF27, RF36, RF54                                                                   |
| P5                 | Recepción y faltantes sin registro formal              | RF29, RF30, RF31                                                                                     |
| P6                 | Dependencia de la conectividad en la unidad minera     | RF08                                                                                                 |
| P7                 | Ausencia de datos e historial                          | RF05, RF06, RF09, RF10, RF13, RF18, RF19, RF20, RF23, RF44, RF45, RF46, RF47, RF51, RF52, RF53, RF54 |
| P8                 | Equipos en mantenimiento sin seguimiento               | RF32, RF33, RF34, RF35, RF36, RF37, RF38, RF39, RF40                                                 |

### 11.2. De los requerimientos a las épicas

| **Épica** | **Módulo**                               | **Requerimientos** | **Cantidad** |
|-----------|------------------------------------------|--------------------|--------------|
| E01       | A. Acceso y usuarios                     | RF01 a RF04        | 4            |
| E02       | B. Registro de pedidos                   | RF05 a RF13        | 9            |
| E03       | C. Atención en la oficina administrativa | RF14 a RF23        | 10           |
| E04       | D. Despacho y traslado                   | RF24 a RF28, RF54  | 6            |
| E05       | E. Recepción y faltantes                 | RF29 a RF31        | 3            |
| E06       | F. Mantenimiento de equipos              | RF32 a RF40        | 9            |
| E07       | G. Notificaciones y alertas              | RF41 a RF43        | 3            |
| E08       | H. Auditoría, historial y consulta       | RF44 a RF47        | 4            |
| E01       | I. Catálogos y parámetros                | RF48 a RF50        | 3            |
| E09       | J. Reportes                              | RF51 a RF53        | 3            |

En total se especifican 54 requerimientos funcionales (42 esenciales, 11 importantes y 1 deseable), 22 requerimientos no funcionales y 26 reglas de negocio. La relación entre requerimientos e historias de usuario se establecerá en el product backlog (D04).

## 12. VERIFICACIÓN Y VALIDACIÓN

Cada requerimiento se verificará con uno o más de los métodos siguientes, que se detallarán en el plan y los casos de prueba (D09):

| **Método**   | **Aplicación**                                                                                                              |
|--------------|-----------------------------------------------------------------------------------------------------------------------------|
| Prueba       | Ejecución de casos de prueba unitarios, de integración y de aceptación sobre las reglas de negocio y los flujos principales |
| Demostración | Uso del sistema por usuarios de ambas sedes en cada revisión de sprint                                                      |
| Inspección   | Revisión de documentos, código, configuración y base de datos                                                               |
| Análisis     | Medición de tiempos y de volumen de datos para los requerimientos de rendimiento y de usabilidad                            |

La validación de esta especificación se realizará con la Gerencia General y con los usuarios clave de la unidad minera y de la oficina administrativa antes de iniciar el diseño. Los cambios posteriores se gestionarán mediante el product backlog y quedarán registrados en una nueva versión de este documento.

## 13. ASPECTOS PENDIENTES DE DEFINIR

| **N.º** | **Aspecto**                                                          | **Tratamiento previsto**                                                                                                                                                                                                                                                                              |
|---------|----------------------------------------------------------------------|-------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| 1       | Registro del monto de lo comprado (RF22)                             | Requerimiento deseable; se decidirá con la Gerencia General antes del diseño de la base de datos                                                                                                                                                                                                      |
| 2       | Registro del costo de la reparación de un equipo                     | Se mantiene fuera de la versión 1.0, pues el taller no entrega información                                                                                                                                                                                                                            |
| 3       | Plazos de las alertas por pedidos no leídos o con ítems sin decisión | Se proponen 30 minutos para los pedidos urgentes y tres horas para los regulares, configurables por el Administrador (RF50)                                                                                                                                                                           |
| 4       | Nombre legal de la empresa para los documentos                       | Se usará la razón social que figura en el RUC, confirmada por la Gerencia General                                                                                                                                                                                                                     |
| 5       | Proveedor y plan del servidor en la nube                             | Se definirá en la arquitectura (D06). Los planes gratuitos evaluados suspenden el servicio por inactividad, no incluyen respaldos ni tareas programadas o eliminan la base de datos al vencer, por lo que no cumplen RNF07 ni RNF08 ni permiten las alertas (RF43); se requiere un plan de bajo costo |

## 14. APROBACIÓN

Mediante la suscripción del presente documento se da conformidad a la especificación de requerimientos de software, que servirá de base para las historias de usuario, el diseño, la construcción y las pruebas del sistema.

Huánuco, 27 de noviembre de 2026.

- Firma: **Rubén Omonte Veramendi**, Gerente General – CONSMIN E.I.R.L.
- Firma: **Adler Clin Omonte Sánchez**, Responsable del proyecto
