# D01 – Acta de inicio del proyecto

> Fuente: versión final del expediente técnico (DOCX del 16/12/2026), convertida a Markdown sin cambiar el contenido. Las imágenes están en `img/D01/`. Si este texto y el DOCX difieren, manda el DOCX.

## 1. DATOS GENERALES DEL PROYECTO

| **Nombre del proyecto**      | Sistema web de gestión de requerimientos y despachos entre la unidad minera y la oficina administrativa |
|------------------------------|---------------------------------------------------------------------------------------------------------|
| **Empresa**                  | CONSMIN E.I.R.L. – Construcción y Minería                                                               |
| **Sedes involucradas**       | Oficina administrativa y Concesión Minera                                                               |
| **Área usuaria**             | Logística y Operaciones                                                                                 |
| **Patrocinador**             | Gerencia General – Rubén Omonte Veramendi                                                               |
| **Responsable del proyecto** | Adler Clin Omonte Sánchez                                                                               |
| **Institución académica**    | Universidad de Huánuco                                                                                  |
| **Fecha de inicio**          | Lunes 02 de noviembre de 2026                                                                           |
| **Fecha de cierre**          | Viernes 29 de enero de 2027                                                                             |
| **Duración**                 | Tres (3) meses – trece (13) semanas                                                                     |
| **Código del documento**     | D01 – Acta de inicio · Versión 1.0                                                                      |

## 2. ANTECEDENTES Y JUSTIFICACIÓN

CONSMIN E.I.R.L. es una empresa del sector construcción y minería con sede en la ciudad de Huánuco. Sus operaciones se desarrollan en dos sedes: la unidad minera, con una dotación aproximada de diez trabajadores, y la oficina administrativa, con cinco o seis colaboradores. Entre ambas sedes se gestiona de forma continua el abastecimiento de víveres, herramientas, equipos de protección personal, combustible y repuestos, así como el traslado de equipos que requieren mantenimiento.

El traslado entre ambas sedes demanda aproximadamente tres horas en camioneta y un tiempo mayor en volquete; por lo general se realiza un viaje diario. En la actualidad, los requerimientos se comunican mediante llamadas telefónicas, aplicaciones de mensajería instantánea o listas manuscritas; se atienden sin un responsable designado y no se registran de manera formal. Cuando un requerimiento se revisa con retraso, se omite o se atiende de forma incompleta, las labores de la unidad minera pueden verse interrumpidas, con el consiguiente costo operativo.

El abastecimiento oportuno de la unidad minera y el control del mantenimiento de los equipos son condiciones necesarias para la continuidad y la seguridad de las operaciones. En ese contexto, el presente proyecto propone una solución informática que formalice, registre y haga trazable dicho proceso.

Asimismo, el proyecto permite aplicar el ciclo completo de la ingeniería de software (análisis, diseño, construcción, pruebas y despliegue) sobre una necesidad real de la organización.

## 3. DESCRIPCIÓN DEL PROBLEMA

**Problema central:** Los requerimientos de la unidad minera se extravían, se omiten o se atienden con retraso, debido a la inexistencia de un canal único de comunicación, de un registro del responsable de su atención y de un seguimiento de su estado hasta la recepción. La misma situación se presenta en el traslado de equipos hacia y desde el taller de mantenimiento.

| **Situación observada**                                                               | **Consecuencia**                                                    |
|---------------------------------------------------------------------------------------|---------------------------------------------------------------------|
| Requerimientos dispersos en llamadas, mensajería instantánea y documentos manuscritos | Ítems omitidos o atendidos de forma parcial                         |
| Requerimientos revisados horas después de su emisión                                  | Adquisiciones fuera de horario o postergadas al día siguiente       |
| Recepción del requerimiento por varias personas sin responsable designado             | Duplicidad de compras o requerimientos desatendidos                 |
| Guía de despacho manuscrita, incompleta y susceptible de extravío                     | Desconocimiento de lo enviado, del vehículo utilizado y de la fecha |
| Conformidad de recepción únicamente en formato físico                                 | Faltantes no detectados ni repuestos                                |
| Traslado de equipos a mantenimiento sin registro                                      | Desconocimiento de su ubicación, estado y fecha de retorno          |
| Ausencia de información histórica                                                     | Falta de sustento para la toma de decisiones                        |

## 4. OBJETIVOS

### 4.1. Objetivo general

Optimizar la gestión de requerimientos entre la unidad minera y la oficina administrativa de CONSTRUCCION Y MINERIA E.I.R.L.TDEA mediante un sistema web que permita registrar, asignar, dar seguimiento y cerrar cada requerimiento y cada traslado de equipos.

### 4.2. Objetivos específicos

1\. Modelar el proceso actual de gestión de requerimientos e identificar sus problemas y causas.
2\. Diseñar el proceso propuesto con perfiles, estados y responsabilidades definidos.
3\. Especificar, diseñar, construir y probar el sistema conforme a buenas prácticas de ingeniería de software.
4\. Proveer a la empresa visibilidad y control sobre cada requerimiento y cada equipo en mantenimiento, desde su solicitud hasta su recepción en la unidad minera, a fin de reducir las omisiones, la atención tardía y los faltantes no detectados.

## 5. ALCANCE DEL PROYECTO

### 5.1. Incluye

- Registro de requerimientos desde la unidad minera, con conservación de borradores ante interrupciones de conectividad.
- Atención en la oficina administrativa: revisión, decisión por ítem (compra, atención con stock de almacén, postergación, no envío, entre otras) y designación de responsables de compra.
- Registro del despacho, del vehículo y del conductor, con emisión de guía impresa.
- Conformidad de recepción por ítem y gestión de faltantes.
- Seguimiento de equipos en mantenimiento: estados, tiempos y responsables.
- Notificaciones a ambas sedes, auditoría completa de operaciones, historial y reportes.
- Documentación técnica y de usuario, despliegue y capacitación.

### 5.2. No incluye

- Pesaje, tara e ingresos de mineral, que corresponden a otro sistema de la empresa.
- Inventario y control de entradas y salidas del almacén.
- Contabilidad, facturación, comprobantes de compra y aprobaciones por monto.
- Rastreo satelital, control de combustible y mantenimiento de la flota vehicular.
- Aplicaciones nativas publicadas en tiendas de aplicaciones.

## 6. INTERESADOS Y ROLES

| **Interesado**                                       | **Rol en el proyecto**                                                            | **Perfil en el sistema**  |
|------------------------------------------------------|-----------------------------------------------------------------------------------|---------------------------|
| Gerencia General – Rubén Omonte Veramendi            | Patrocinador; aprueba el alcance, los entregables y la conformidad final          | Administrador             |
| Adler Clin Omonte Sánchez                            | Responsable del proyecto: análisis, diseño, construcción, pruebas y documentación | Administrador             |
| Jefe general y jefe operativo de la concesión minera | Usuarios finales; emiten requerimientos y confirman recepciones                   | Personal de Unidad Minera |
| Encargado de cocina de la concesión minera           | Usuario final; emite requerimientos de insumos                                    | Personal de Unidad Minera |
| Personal de la oficina administrativa                | Usuarios finales; atienden, adquieren y despachan                                 | Personal de Oficina       |
| Conductores                                          | Reciben la guía de despacho impresa                                               | Sin acceso                |

## 7. REQUISITOS DE ALTO NIVEL

- Tres perfiles de usuario: Personal de Unidad Minera, Personal de Oficina y Administrador, con cuentas individuales.
- Acceso web desde dispositivos móviles Android e iOS y desde computadoras.
- Garantía de que ningún requerimiento se pierda: borradores locales ante interrupciones y envío sin duplicados.
- Estado visible de cada ítem para ambas sedes, con su historial de cambios.
- Registro de toda operación en la auditoría del sistema; ningún registro se elimina físicamente.
- Notificaciones sobre requerimientos nuevos, requerimientos pendientes de atención, despachos y faltantes.
- Registro de un requerimiento de cinco ítems en menos de tres minutos.
- Diseño compatible con el sistema de ingresos de mineral de la empresa, para una futura integración.

## 8. ENTREGABLES

| **Código** | **Entregable**                                     | **Fase**            | **Fecha de entrega** |
|------------|----------------------------------------------------|---------------------|----------------------|
| D01        | Acta de inicio del proyecto                        | Inicio              | 02/11/2026           |
| D02        | Diagnóstico del proceso (AS-IS y TO-BE en BPMN)    | Análisis            | 20/11/2026           |
| D03        | Especificación de requerimientos de software (ERS) | Análisis            | 27/11/2026           |
| D04        | Product backlog e historias de usuario             | Análisis            | 27/11/2026           |
| D05        | Prototipos de interfaz (mockups)                   | Diseño              | 04/12/2026           |
| D06        | Documento de arquitectura                          | Diseño              | 11/12/2026           |
| D07        | Diseño de base de datos                            | Diseño              | 11/12/2026           |
| D08        | Diseño detallado (UML)                             | Diseño              | 16/12/2026           |
| D09        | Plan y casos de prueba                             | Construcción        | 22/01/2027           |
| D10        | Registro de incidentes                             | Construcción        | 22/01/2027           |
| D11        | Control de versiones (repositorio Git)             | Construcción        | 22/01/2027           |
| D12        | Bitácora de sprints                                | Construcción        | 22/01/2027           |
| D13        | Manual técnico                                     | Despliegue y cierre | 29/01/2027           |
| D14        | Manual de usuario                                  | Despliegue y cierre | 29/01/2027           |
| D15        | Acta de entrega y conformidad                      | Despliegue y cierre | 29/01/2027           |
| D16        | Informe final del proyecto                         | Despliegue y cierre | 29/01/2027           |
| —          | Sistema web desplegado y en operación              | Despliegue y cierre | 29/01/2027           |

## 9. METODOLOGÍA DE TRABAJO

Se aplicará **Scrum adaptado a un desarrollador, complementado con un tablero Kanban (Scrumban)**: product backlog de historias de usuario priorizadas, sprints de una semana con un incremento funcional al cierre de cada uno, tablero visual de trabajo y revisión de cada incremento con el patrocinador.

La construcción seguirá un enfoque de **desarrollo dirigido por especificaciones**: cada funcionalidad se especifica y se aprueba antes de su implementación, con asistencia de herramientas de inteligencia artificial bajo la revisión del responsable. Se emplearán control de versiones con Git, registro de incidentes y pruebas de las reglas de negocio. Las tecnologías previstas son Angular, Django y PostgreSQL.

## 10. CRONOGRAMA DE HITOS

| **Fase**                                  | **Actividades principales**                                                                                                                 | **Inicio** | **Fin**    |
|-------------------------------------------|---------------------------------------------------------------------------------------------------------------------------------------------|------------|------------|
| 1\. Inicio y levantamiento de información | Acta de inicio; entrevistas al personal de la unidad minera y de la oficina administrativa; revisión de formatos y documentos de la empresa | 02/11/2026 | 13/11/2026 |
| 2\. Análisis                              | Diagnóstico AS-IS y TO-BE; problemas y causas; especificación de requerimientos; historias de usuario                                       | 16/11/2026 | 27/11/2026 |
| 3\. Diseño (Sprint 0)                     | Prototipos, arquitectura, base de datos, diseño detallado y preparación del entorno de trabajo                                              | 30/11/2026 | 16/12/2026 |
| 4\. Construcción (Sprints 1 a 5)          | Desarrollo incremental, pruebas y revisión semanal con el patrocinador                                                                      | 17/12/2026 | 22/01/2027 |
| 5\. Despliegue y cierre                   | Despliegue en la nube, capacitación, manuales, acta de entrega y conformidad e informe final                                                | 25/01/2027 | 29/01/2027 |

**Hitos:** acta de inicio aprobada (02/11/2026) · especificación de requerimientos validada (27/11/2026) · diseño aprobado (16/12/2026) · versión 1.0 funcional (22/01/2027) · entrega y conformidad (29/01/2027).

## 11. SUPUESTOS Y RESTRICCIONES

### 11.1. Supuestos

- La Gerencia General respalda que los requerimientos se gestionen exclusivamente a través del sistema.
- Cada usuario dispone de un dispositivo móvil propio y de una cuenta individual.
- La unidad minera cuenta con conexión satelital a internet estable durante la jornada laboral.
- El personal de ambas sedes participa en las entrevistas y en las revisiones que se requieran.

### 11.2. Restricciones

- El proyecto es ejecutado por un único desarrollador, quien es a la vez su responsable.
- Plazo total de tres (3) meses.
- Presupuesto de infraestructura reducido: se priorizan servicios gratuitos o de bajo costo.
- Usuarios con escasa práctica en el registro formal de información: la interfaz debe ser sencilla.

## 12. RIESGOS INICIALES

| **Riesgo**                                                                      | **Prob.** | **Impacto** | **Respuesta**                                                                         |
|---------------------------------------------------------------------------------|-----------|-------------|---------------------------------------------------------------------------------------|
| Los usuarios continúan empleando la mensajería instantánea en lugar del sistema | Alta      | Alto        | Prototipos validados, interfaz mínima, capacitación y respaldo de la Gerencia General |
| El plazo resulta insuficiente para el alcance definido                          | Media     | Alto        | Priorización MoSCoW; se recorta lo deseable antes que lo esencial                     |
| Ampliación del alcance hacia inventario u otros procesos                        | Media     | Alto        | Límites establecidos en la presente acta; todo cambio se gestiona mediante el backlog |
| Pérdida de requerimientos por interrupciones de conectividad                    | Baja      | Medio       | Borradores locales e identificador único por requerimiento                            |
| Curva de aprendizaje de las tecnologías                                         | Media     | Medio       | Prueba técnica temprana en el Sprint 0                                                |
| Pérdida de datos en producción                                                  | Baja      | Alto        | Copias de respaldo diarias y prueba de restauración                                   |

## 13. RECURSOS

- **Humanos:** responsable del proyecto; personal de ambas sedes para entrevistas y revisiones.
- **Tecnológicos:** computadora del responsable, dispositivos móviles de los usuarios, conexión satelital en la unidad minera e internet en la oficina administrativa.
- **Software:** herramientas de código abierto o gratuitas (Angular, Django, PostgreSQL, Git y herramientas de modelado y prototipado).
- **Infraestructura:** entorno local durante el desarrollo y servidor en la nube de bajo costo para producción.

## 14. CRITERIOS DE ACEPTACIÓN DEL PROYECTO

- El sistema permite registrar, atender, despachar y recepcionar requerimientos de principio a fin.
- Los equipos en mantenimiento pueden seguirse desde el reporte de la falla hasta su retorno a la unidad minera.
- Se aprueban las pruebas de aceptación de las historias de usuario esenciales.
- El sistema se encuentra desplegado y en operación en ambas sedes.
- Se entregan los documentos D01 a D16.
- La Gerencia General suscribe el acta de entrega y conformidad.

## 15. APROBACIÓN

Mediante la suscripción de la presente acta se aprueba el inicio del proyecto, así como su alcance, objetivos y cronograma, y se autoriza al responsable a efectuar el levantamiento de información con el personal de la empresa.

Huánuco, 02 de noviembre de 2026.

- Firma: **Rubén Omonte Veramendi**, Gerente General – CONSMIN E.I.R.L.
- Firma: **Adler Clin Omonte Sánchez**, Responsable del proyecto
