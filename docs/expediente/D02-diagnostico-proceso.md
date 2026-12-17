# D02 – Diagnóstico del proceso actual

> Fuente: versión final del expediente técnico (DOCX del 16/12/2026), convertida a Markdown sin cambiar el contenido. Las imágenes están en `img/D02/`. Si este texto y el DOCX difieren, manda el DOCX.

## 1. DATOS GENERALES DEL DOCUMENTO

| **Nombre del proyecto**      | Sistema web de gestión de requerimientos y despachos entre la unidad minera y la oficina administrativa |
|------------------------------|---------------------------------------------------------------------------------------------------------|
| **Documento**                | Diagnóstico del proceso                                                                                 |
| **Empresa**                  | Construcción y Minería E.I.R.L.TDEA – CONSMIN E.I.R.L.TDEA                                              |
| **Sedes involucradas**       | Oficina administrativa y Concesión Minera                                                               |
| **Área usuaria**             | Logística y Operaciones                                                                                 |
| **Patrocinador**             | Gerencia General – Rubén Omonte Veramendi                                                               |
| **Responsable del proyecto** | Adler Clin Omonte Sánchez                                                                               |
| **Fase del proyecto**        | Análisis (16/11/2026 – 27/11/2026)                                                                      |
| **Fecha de emisión**         | Viernes 20 de noviembre de 2026                                                                         |
| **Documento de referencia**  | D01 – Acta de inicio del proyecto                                                                       |
| **Notación y herramienta**   | BPMN 2.0, modelado en draw.io                                                                           |
| **Código del documento**     | D02 – Diagnóstico del proceso · Versión 1.0                                                             |

## 2. INTRODUCCIÓN

El presente documento corresponde al entregable D02 del proyecto y constituye el primer producto de la fase de Análisis. En él se describe y modela el proceso con el que actualmente se atienden los requerimientos de la unidad minera y el traslado de equipos a mantenimiento (situación actual o AS-IS), se analizan sus problemas y causas, y se plantea el proceso que regirá una vez implementado el sistema web (situación propuesta o TO-BE).

El diagnóstico se sustenta en las entrevistas realizadas al personal de la unidad minera y de la oficina administrativa durante la fase de Inicio y levantamiento de información, así como en la revisión de los formatos que la empresa emplea en la actualidad. Sus resultados son la base de la especificación de requerimientos de software (D03) y del product backlog (D04).

## 3. OBJETIVO Y ALCANCE DEL DIAGNÓSTICO

### 3.1. Objetivo

Modelar el proceso actual de gestión de requerimientos y de traslado de equipos entre la unidad minera y la oficina administrativa, identificar sus problemas y causas, y diseñar el proceso propuesto con perfiles, estados y responsabilidades definidos, conforme a los objetivos específicos 1 y 2 del acta de inicio del proyecto.

### 3.2. Alcance

El diagnóstico comprende dos procesos:

- **Atención de requerimientos:** desde que surge una necesidad de víveres, herramientas, equipos de protección personal, combustible, repuestos u otros insumos en la unidad minera hasta la recepción conforme de lo despachado.
- **Traslado y mantenimiento de equipos:** desde que un equipo de la unidad minera presenta una falla hasta su retorno y puesta en operación, incluido su paso por el taller externo.

No forman parte del diagnóstico el pesaje e ingreso de mineral, el inventario del almacén, la contabilidad y facturación, ni el control de la flota vehicular, por encontrarse fuera del alcance aprobado en el acta de inicio.

## 4. METODOLOGÍA Y NOTACIÓN EMPLEADA

### 4.1. Técnicas de levantamiento de información

- **Entrevistas semiestructuradas** al jefe general y al jefe operativo de la concesión minera, al encargado de cocina y al personal de la oficina administrativa.
- **Observación directa** de la recepción de requerimientos en la oficina administrativa, de la preparación de la carga y de la verificación de lo recibido en la unidad minera.
- **Revisión documental** de las listas de requerimientos, de la guía de despacho manuscrita y del formato físico de conformidad de recepción.

### 4.2. Modelado de procesos

Los procesos se modelaron con la notación BPMN 2.0 (Business Process Model and Notation) en la herramienta draw.io. Cada diagrama representa a la empresa como un pool con un carril por rol participante; los proveedores y el taller externo se representan como pools contraídos, pues sus actividades internas no forman parte del diagnóstico. En los diagramas AS-IS se señalan los puntos críticos con los códigos P1 a P8 descritos en el numeral 8.

| **Elemento BPMN**                 | **Significado en los diagramas**                                    |
|-----------------------------------|---------------------------------------------------------------------|
| Evento de inicio / de fin         | Hecho que inicia el proceso / resultado con el que concluye         |
| Tarea de usuario                  | Actividad que una persona realiza en el sistema web (proceso TO-BE) |
| Tarea manual                      | Actividad física o realizada sin apoyo de un sistema                |
| Tarea de servicio                 | Actividad que el sistema web ejecuta de forma automática            |
| Compuerta exclusiva               | Punto de decisión en el que solo se sigue uno de los caminos        |
| Evento intermedio de temporizador | Espera hasta una fecha o durante un periodo                         |
| Evento intermedio de mensaje      | Espera de una comunicación de un participante externo               |
| Flujo de secuencia                | Orden en que se ejecutan las actividades                            |
| Flujo de mensaje                  | Comunicación con un participante externo (proveedores o taller)     |
| Pool y carril                     | Organización participante y rol responsable de cada actividad       |

## 5. DESCRIPCIÓN DE LA ORGANIZACIÓN Y DEL PROCESO

CONSTRUCCION Y MINERIA E.I.R.L.TDEA es una empresa del sector construcción y minería con sede en la ciudad de Huánuco. Opera en dos sedes: la concesión minera, con una dotación aproximada de diez trabajadores, y la oficina administrativa, con cinco o seis colaboradores. La oficina administrativa abastece a la unidad minera y gestiona el mantenimiento de sus equipos.

El traslado entre ambas sedes demanda aproximadamente tres horas en camioneta y un tiempo mayor en volquete. La empresa dispone de tres a cuatro vehículos y, por lo general, realiza un viaje diario; en ocasiones, los volquetes parten de madrugada y transportan la carga pendiente. Los requerimientos son frecuentes, con un número variable de ítems, y los sábados se concentra el requerimiento semanal de víveres.

La oficina administrativa cuenta con un almacén que mantiene existencias de herramientas y de algunos insumos; lo que no se encuentra en almacén se adquiere a diversos proveedores. Las adquisiciones no requieren aprobación previa ni están sujetas a un límite de monto.

## 6. PARTICIPANTES DEL PROCESO

| **Participante**                                     | **Participación actual**                                                                      | **Perfil en el sistema**            |
|------------------------------------------------------|-----------------------------------------------------------------------------------------------|-------------------------------------|
| Jefe general y jefe operativo de la concesión minera | Consolidan y emiten los requerimientos; verifican y dan conformidad a lo recibido             | Personal de Unidad Minera           |
| Encargado de cocina de la concesión minera           | Emite los requerimientos de insumos de cocina                                                 | Personal de Unidad Minera           |
| Trabajadores de la unidad minera                     | Comunican sus necesidades al jefe de forma verbal                                             | Sin acceso (lo registra su jefe)    |
| Personal de la oficina administrativa                | Recibe los requerimientos, decide su atención, compra, prepara y despacha la carga            | Personal de Oficina                 |
| Responsable de compra                                | Colaborador de la oficina designado para adquirir los ítems (de uno a tres por requerimiento) | Personal de Oficina                 |
| Conductor                                            | Traslada la carga y los equipos entre ambas sedes                                             | Sin acceso (recibe la guía impresa) |
| Gerencia General                                     | Patrocina el proyecto y supervisa la operación                                                | Administrador                       |
| Proveedores y taller externo                         | Venden los insumos y reparan los equipos                                                      | Externos al sistema                 |

## 7. PROCESO ACTUAL (AS-IS)

### 7.1. Atención de requerimientos

Cuando surge una necesidad en la unidad minera, el trabajador la comunica de forma verbal a su jefe, quien consolida los requerimientos en una lista sin formato y la envía a la oficina administrativa por llamada telefónica, por mensajería instantánea o mediante una nota manuscrita. El requerimiento llega a todo el personal de la oficina; no existe un responsable asignado ni un horario de corte, de modo que su revisión depende de que alguien lo lea y lo asuma, lo cual ocurre con frecuencia horas después de su envío.

Una vez revisado, se designa de palabra a quién atenderá. Si el artículo existe en el almacén, se retira sin registro; en caso contrario, el responsable de compra lo adquiere a un proveedor, incluso fuera del horario de atención o de madrugada. La carga se prepara con una guía manuscrita que, con frecuencia, no consigna la placa del vehículo ni el nombre del conductor, y se envía en el vehículo del día. En la unidad minera, el jefe pesa y verifica la carga contra la lista; si está completa, firma la conformidad en un formato físico, y si falta algún ítem, lo reclama por llamada o mensajería sin que el faltante quede registrado. La Figura 1 representa este proceso.

| **N.º** | **Actividad**                               | **Responsable**                  | **Observación**                                           |
|---------|---------------------------------------------|----------------------------------|-----------------------------------------------------------|
| 1       | Comunicar la necesidad al jefe              | Trabajadores de la unidad minera | De forma verbal                                           |
| 2       | Consolidar los requerimientos en una lista  | Jefe general o jefe operativo    | Lista sin formato                                         |
| 3       | Enviar el requerimiento                     | Jefe general o jefe operativo    | Llamada, mensajería o nota; sujeto a la conectividad (P6) |
| 4       | Recibir y revisar el requerimiento          | Personal de oficina              | Sin responsable ni horario de corte (P1, P2)              |
| 5       | Designar quién atiende                      | Personal de oficina              | Designación verbal (P3)                                   |
| 6       | Retirar del almacén o comprar a proveedores | Almacén / responsable de compra  | Sin registro (P7)                                         |
| 7       | Preparar la carga y la guía                 | Personal de oficina              | Guía manuscrita incompleta (P4)                           |
| 8       | Trasladar la carga                          | Conductor                        | Un viaje diario, aproximadamente tres horas               |
| 9       | Verificar, pesar y dar conformidad          | Jefe general o jefe operativo    | Conformidad en papel; faltantes sin registro (P5)         |

**Figura 1. Proceso actual (AS-IS) de atención de requerimientos entre la unidad minera y la oficina administrativa**

![Figura 1. Proceso actual (AS-IS) de atención de requerimientos entre la unidad minera y la oficina administrativa](img/D02/figura-01-proceso-actual-as-is-de-atencion-de-requerimientos.png)

*Fuente: elaboración propia en draw.io, notación BPMN 2.0.*

### 7.2. Traslado y mantenimiento de equipos

Cuando un equipo falla en la unidad minera, el personal informa la falla por llamada o mensajería y lo carga en el vehículo de retorno. En la oficina, el equipo se recibe sin registro y se lleva a un taller externo, que no proporciona información sobre la reparación; tras varios días de espera, el equipo se recoge, se deja en el almacén sin registro y se incluye en el siguiente viaje a la unidad minera. En ningún momento se conoce con certeza dónde se encuentra el equipo ni cuánto tiempo ha permanecido en cada etapa. La Figura 2 representa este proceso.

| **N.º** | **Actividad**                                  | **Responsable**                 | **Observación**                        |
|---------|------------------------------------------------|---------------------------------|----------------------------------------|
| 1       | Informar la falla por llamada o mensajería     | Personal de la unidad minera    | Sin registro de la falla               |
| 2       | Cargar el equipo en el vehículo de retorno     | Personal de la unidad minera    | —                                      |
| 3       | Trasladar el equipo a la oficina               | Conductor                       | Sin guía ni registro del traslado      |
| 4       | Recibir el equipo y llevarlo al taller externo | Personal de oficina             | Sin registro de entrega                |
| 5       | Esperar la reparación                          | Personal de oficina             | Tiempo no medido; el taller no informa |
| 6       | Recoger el equipo y dejarlo en almacén         | Personal de oficina             | Sin registro de ubicación              |
| 7       | Enviar el equipo en el siguiente viaje         | Personal de oficina y conductor | Fecha de retorno incierta              |
| 8       | Recibir el equipo y reanudar la operación      | Personal de la unidad minera    | Sin cierre ni historial                |

**Figura 2. Proceso actual (AS-IS) de traslado y mantenimiento de equipos**

![Figura 2. Proceso actual (AS-IS) de traslado y mantenimiento de equipos](img/D02/figura-02-proceso-actual-as-is-de-traslado-y-mantenimiento-de.png)

*Fuente: elaboración propia en draw.io, notación BPMN 2.0.*

## 8. ANÁLISIS DEL PROCESO ACTUAL

### 8.1. Problemas identificados

| **Código** | **Problema**                                           | **Efecto en la operación**                                                   |
|------------|--------------------------------------------------------|------------------------------------------------------------------------------|
| P1         | Requerimientos olvidados o que nadie asume             | Ítems no enviados; labores interrumpidas en la unidad minera                 |
| P2         | Lectura tardía de los requerimientos                   | Compras fuera de horario o postergadas al día siguiente                      |
| P3         | Ausencia de un responsable asignado                    | Compras duplicadas o requerimientos desatendidos                             |
| P4         | Despacho sin trazabilidad (guía manuscrita incompleta) | Se desconoce qué se envió, en qué vehículo, con qué conductor y en qué fecha |
| P5         | Recepción y faltantes sin registro formal              | Faltantes no detectados ni repuestos                                         |
| P6         | Dependencia de la conectividad en la unidad minera     | Requerimientos incompletos o no enviados                                     |
| P7         | Ausencia de datos e historial                          | Falta de sustento para el seguimiento, la auditoría y la toma de decisiones  |
| P8         | Equipos en mantenimiento sin seguimiento               | Se desconocen su ubicación, su estado y su fecha de retorno                  |

### 8.2. Análisis de causas

Las causas se agruparon según las categorías del diagrama de causa y efecto (Ishikawa), en relación con el problema central definido en el acta de inicio: los requerimientos de la unidad minera se extravían, se omiten o se atienden con retraso.

| **Categoría**       | **Causas identificadas**                                                                                                                                                                                                        |
|---------------------|---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| Método              | No existe un procedimiento formal de atención; no hay responsable asignado ni horario de corte; las decisiones y designaciones se comunican de palabra                                                                          |
| Personas            | La atención se comparte entre cinco y seis colaboradores sin funciones definidas; el hábito de usar mensajería instantánea dificulta el registro formal                                                                         |
| Medios y tecnología | No se dispone de un sistema de información; la comunicación depende de llamadas y de mensajería instantánea, y la conexión satelital de la unidad minera, aunque estable durante la jornada, puede interrumpirse ocasionalmente |
| Información         | Las listas de requerimientos no tienen formato; la guía de despacho es manuscrita e incompleta; la conformidad solo consta en papel; no se conserva historial                                                                   |
| Logística           | Un viaje diario de aproximadamente tres horas, con tres a cuatro vehículos; los volquetes salen de madrugada con la carga pendiente                                                                                             |
| Entorno             | Ubicación alejada de la concesión minera y varios proveedores con horarios de atención distintos                                                                                                                                |

### 8.3. Puntos críticos del proceso

- **Recepción del requerimiento en la oficina:** concentra los problemas P1, P2 y P3; es el punto en el que un requerimiento puede perderse sin que nadie lo advierta.
- **Despacho:** la guía manuscrita incompleta (P4) impide saber qué se envió y en qué vehículo.
- **Recepción en la unidad minera:** la conformidad en papel y el reclamo verbal de faltantes (P5) impiden reponer lo que no llegó.
- **Permanencia de equipos en el taller y en el almacén:** sin registro de etapas ni tiempos (P8).

## 9. PROCESO PROPUESTO (TO-BE)

### 9.1. Principios del proceso propuesto

- Todo requerimiento se registra en el sistema web con un código único y queda visible para ambas sedes.
- Ningún requerimiento se pierde: si no hay conexión, se conserva como borrador y se envía sin duplicados al restablecerse.
- La oficina decide la atención por ítem y cada decisión queda registrada con su responsable.
- El despacho y la recepción se registran ítem por ítem, con guía impresa para el conductor.
- El sistema notifica, alerta y registra cada operación en la auditoría; ningún registro se elimina físicamente.

### 9.2. Atención de requerimientos

El personal de la unidad minera registra el pedido en el sistema, que le asigna el código PED-AAAA-NNNNN, registra la auditoría y notifica a todo el personal de la oficina. Si el pedido no se lee o no se toma dentro del plazo establecido, el sistema emite una alerta. Al revisar el pedido queda registrada la lectura; si algún ítem requiere aclaración, la oficina envía una consulta que la unidad minera responde en el sistema.

La oficina decide la atención de cada ítem según las opciones de la tabla siguiente. Despachada la carga, el sistema genera la guía DES-AAAA-NNNNN con el vehículo y el conductor, y notifica a la unidad minera, donde se confirma la recepción ítem por ítem. Los faltantes y las observaciones regresan a la oficina como ítems pendientes; cuando no quedan pendientes, el pedido se cierra. La Figura 3 representa este proceso.

| **Decisión por ítem** | **Tratamiento en el sistema**                                                                   |
|-----------------------|-------------------------------------------------------------------------------------------------|
| Comprar               | Se asigna un responsable de compra, quien adquiere el ítem y lo marca como comprado             |
| Stock de almacén      | El ítem se separa del almacén para el despacho                                                  |
| Parcial               | Se atiende una parte de la cantidad; el saldo queda pendiente                                   |
| Reemplazo             | Se atiende con un artículo equivalente, registrado como tal                                     |
| Postergar             | Se registra una fecha de reprogramación; llegada la fecha, el ítem vuelve a revisión            |
| Consultar             | Se envía una consulta a la unidad minera y el ítem espera su respuesta                          |
| No enviar             | Se registra el motivo y el ítem pasa a la bandeja de no enviados, desde donde puede reevaluarse |

*En la Figura 3, las decisiones «Parcial» y «Reemplazo» siguen el camino de «Stock de almacén» o de «Comprar», según el origen del artículo.*

**Figura 3. Proceso propuesto (TO-BE) de atención de requerimientos con el sistema web**

![Figura 3. Proceso propuesto (TO-BE) de atención de requerimientos con el sistema web](img/D02/figura-03-proceso-propuesto-to-be-de-atencion-de-requerimient.png)

*Fuente: elaboración propia en draw.io, notación BPMN 2.0.*

### 9.3. Traslado y mantenimiento de equipos

El personal de la unidad minera reporta la falla, con lo que el sistema genera la orden MAN-AAAA-NNNNN, y registra el despacho del equipo hacia la oficina. La oficina registra la llegada del equipo, su entrega al taller externo y, al recibir el aviso del taller, su recojo y su ingreso al almacén, o su baja si no tiene reparación. El equipo se incluye en un despacho hacia la unidad minera y la unidad minera confirma su recepción, momento en el que el sistema cierra la orden y calcula el tiempo de cada etapa. Dado que el taller no brinda información, todos los registros los efectúa el personal de la empresa. La Figura 4 representa este proceso.

**Figura 4. Proceso propuesto (TO-BE) de traslado y mantenimiento de equipos con el sistema web**

![Figura 4. Proceso propuesto (TO-BE) de traslado y mantenimiento de equipos con el sistema web](img/D02/figura-04-proceso-propuesto-to-be-de-traslado-y-mantenimiento.png)

*Fuente: elaboración propia en draw.io, notación BPMN 2.0.*

## 10. ESTADOS DEL PROCESO PROPUESTO

### 10.1. Estados del ítem

| **Estado**               | **Descripción**                                                                 |
|--------------------------|---------------------------------------------------------------------------------|
| REGISTRADO               | Ítem registrado en el pedido, pendiente de decisión                             |
| EN_CONSULTA              | La oficina envió una consulta a la unidad minera                                |
| POR_COMPRAR              | Se decidió su compra y tiene un responsable asignado                            |
| EN_ALMACEN               | Separado del almacén o comprado, listo para el despacho                         |
| POSTERGADO               | Reprogramado para una fecha posterior                                           |
| DESPACHADO               | Incluido en un despacho con guía                                                |
| RECIBIDO                 | Recepción conforme en la unidad minera                                          |
| RECIBIDO_CON_OBSERVACION | Recibido con una observación registrada                                         |
| FALTANTE                 | No llegó o llegó incompleto; vuelve a la oficina como pendiente                 |
| NO_ENVIADO               | Se decidió no enviarlo, con motivo registrado                                   |
| ANULADO                  | Anulado por el solicitante, por quien registró el pedido o por el Administrador |

### 10.2. Estados del pedido

El estado del pedido no se registra de forma manual: el sistema lo calcula a partir de los estados de sus ítems.

| **Estado**              | **Descripción**                                                                                  |
|-------------------------|--------------------------------------------------------------------------------------------------|
| BORRADOR                | Registrado en el dispositivo, aún no enviado                                                     |
| ENVIADO                 | Recibido por el sistema y notificado a la oficina                                                |
| LEIDO                   | Revisado por un colaborador de la oficina                                                        |
| EN_ATENCION             | Al menos un ítem tiene una decisión de atención                                                  |
| DESPACHO_PARCIAL        | Parte de los ítems ha sido despachada                                                            |
| DESPACHADO              | Todos los ítems por enviar han sido despachados                                                  |
| RECIBIDO_CON_PENDIENTES | Con recepción registrada y con ítems aún pendientes (faltantes, reposiciones u otros por enviar) |
| CERRADO                 | Todos los ítems recibidos, no enviados o anulados                                                |
| ANULADO                 | Pedido anulado                                                                                   |

### 10.3. Estados del equipo en mantenimiento

| **Estado**            | **Descripción**                                                                                             |
|-----------------------|-------------------------------------------------------------------------------------------------------------|
| REPORTADO             | Falla reportada desde la unidad minera                                                                      |
| EN_TRASLADO_A_OFICINA | Incluido en un despacho hacia la oficina                                                                    |
| EN_OFICINA            | Recibido en la oficina administrativa                                                                       |
| EN_TALLER             | Entregado al taller externo                                                                                 |
| EN_ALMACEN            | Reparado, o revisado sin necesidad de taller; espera el despacho hacia la unidad minera                     |
| EN_TRASLADO_A_MINA    | Incluido en un despacho hacia la unidad minera                                                              |
| EN_OPERACION          | En uso en la unidad minera, tras su recepción o porque la falla se resolvió en el sitio; la orden se cierra |
| DADO_DE_BAJA          | Sin reparación posible; la orden se cierra                                                                  |

## 11. COMPARACIÓN ENTRE EL PROCESO ACTUAL Y EL PROPUESTO

| **Aspecto**                   | **Proceso actual (AS-IS)**                                 | **Proceso propuesto (TO-BE)**                                  |
|-------------------------------|------------------------------------------------------------|----------------------------------------------------------------|
| Canal de comunicación         | Llamadas, mensajería instantánea y notas manuscritas       | Sistema web único, con código por pedido                       |
| Conectividad                  | El requerimiento se pierde o queda incompleto              | Borrador local y envío sin duplicados                          |
| Recepción en la oficina       | Depende de que alguien lea y asuma el requerimiento        | Notificación a todo el personal, registro de lectura y alertas |
| Responsable                   | Designación verbal                                         | Responsable registrado por ítem                                |
| Decisión de atención          | Informal y sin registro                                    | Decisión por ítem con estados e historial                      |
| Despacho                      | Guía manuscrita, a menudo incompleta                       | Guía DES impresa con vehículo, conductor e ítems               |
| Recepción en la unidad minera | Conformidad en papel; faltantes reclamados de forma verbal | Conformidad por ítem; faltantes devueltos como pendientes      |
| Equipos en mantenimiento      | Sin registro de ubicación ni de tiempos                    | Orden MAN con estados, tiempos y responsables                  |
| Información para la gestión   | Inexistente                                                | Auditoría, historial y reportes                                |

La tabla siguiente relaciona cada problema identificado en el numeral 8 con su respuesta en el proceso propuesto.

| **Problema** | **Respuesta en el proceso propuesto**                                                    |
|--------------|------------------------------------------------------------------------------------------|
| P1 y P3      | Notificación a todo el personal, alerta si el pedido no se toma y responsable registrado |
| P2           | Registro de la lectura y alerta por pedidos no leídos                                    |
| P4           | Despacho registrado y guía DES impresa                                                   |
| P5           | Conformidad de recepción por ítem y gestión de faltantes                                 |
| P6           | Borradores locales y envío sin duplicados                                                |
| P7           | Auditoría de todas las operaciones, historial y reportes                                 |
| P8           | Orden de mantenimiento con estados, tiempos y responsables                               |

## 12. INDICADORES DE SEGUIMIENTO

Los indicadores siguientes son de apoyo para el seguimiento del proceso propuesto. Dado que el proceso actual no registra datos, no existe una línea base formal; esta se establecerá con la información del primer mes de operación del sistema.

| **Código** | **Indicador**                          | **Forma de cálculo**                                                                                           |
|------------|----------------------------------------|----------------------------------------------------------------------------------------------------------------|
| I1         | Tiempo de lectura del pedido           | Promedio del tiempo entre el envío y la lectura                                                                |
| I2         | Tiempo de atención del pedido          | Promedio del tiempo entre el envío y el despacho                                                               |
| I3         | Pedidos con decisión oportuna          | Pedidos con su primera decisión de atención dentro del plazo configurado para su tipo / pedidos enviados × 100 |
| I4         | Ítems recibidos conformes              | Ítems recibidos sin observación / ítems despachados × 100                                                      |
| I5         | Faltantes por despacho                 | Ítems faltantes / ítems despachados × 100                                                                      |
| I6         | Despachos con recepción confirmada     | Despachos con recepción registrada en el sistema / despachos × 100                                             |
| I7         | Tiempo de los equipos en mantenimiento | Promedio del tiempo por estado, desde el reporte hasta la operación                                            |

## 13. CONCLUSIONES

1\. El proceso actual carece de un canal único, de un responsable asignado y de registros, lo que explica que los requerimientos se omitan, se lean con retraso o se atiendan de forma incompleta.
2\. La recepción del requerimiento en la oficina es el punto más crítico del proceso, pues en ella se originan los problemas P1, P2 y P3.
3\. El despacho y la recepción no dejan constancia verificable, por lo que los faltantes no se detectan ni se reponen de forma oportuna.
4\. El traslado de equipos a mantenimiento no tiene seguimiento, lo que impide conocer su ubicación y planificar su retorno.
5\. El proceso propuesto atiende cada uno de los problemas identificados mediante el registro, los estados, las notificaciones y la auditoría del sistema web.

## 14. RECOMENDACIONES

1\. Validar los diagramas del presente documento con el personal de ambas sedes antes de cerrar la especificación de requerimientos (D03).
2\. Establecer, con respaldo de la Gerencia General, que los requerimientos se gestionen exclusivamente a través del sistema una vez implementado.
3\. Definir el plazo a partir del cual el sistema emitirá la alerta por pedidos no leídos o no tomados.
4\. Registrar los datos del primer mes de operación para establecer la línea base de los indicadores.

## 15. APROBACIÓN

Mediante la suscripción del presente documento se da conformidad al diagnóstico del proceso actual y al proceso propuesto, que servirán de base para la especificación de requerimientos de software del proyecto.

Huánuco, 20 de noviembre de 2026.

- Firma: **Rubén Omonte Veramendi**, Gerente General – CONSMIN E.I.R.L.
- Firma: **Adler Clin Omonte Sánchez**, Responsable del proyecto
