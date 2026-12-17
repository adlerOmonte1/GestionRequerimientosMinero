# D06 – Documento de arquitectura

> **Aviso (17/12/2026).** Este documento es la copia del expediente firmado y no se edita. Hay decisiones posteriores que mandan sobre él (sistema independiente con usuarios propios y sin correo, RF22 retirado, vehículos en catálogos, decisiones del §13, §15, §17 y §11 cerradas). Detalle por documento en [pendientes](../pendientes.md#documentos-del-expediente-que-necesitan-una-versión-nueva); se consolidarán en una versión nueva.

> Fuente: versión final del expediente técnico (DOCX del 16/12/2026), convertida a Markdown sin cambiar el contenido. Las imágenes están en `img/D06/`. Si este texto y el DOCX difieren, manda el DOCX.

## 1. DATOS GENERALES DEL DOCUMENTO

| **Nombre del proyecto**      | Sistema web de gestión de requerimientos y despachos entre la unidad minera y la oficina administrativa                                                                                                       |
|------------------------------|---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| **Documento**                | Documento de arquitectura del sistema (modelo C4 y registro de decisiones ADR)                                                                                                                                |
| **Empresa**                  | Construcción y Minería E.I.R.L.TDEA – CONSMIN E.I.R.L.TDEA                                                                                                                                                    |
| **Patrocinador**             | Gerencia General – Rubén Omonte Veramendi                                                                                                                                                                     |
| **Responsable del proyecto** | Adler Clin Omonte Sánchez                                                                                                                                                                                     |
| **Fase del proyecto**        | Diseño (30/11/2026 – 16/12/2026)                                                                                                                                                                              |
| **Fecha de emisión**         | Miércoles 16 de diciembre de 2026                                                                                                                                                                             |
| **Documentos de referencia** | D01 – Acta de inicio; D02 – Diagnóstico del proceso; D03 – Especificación de requerimientos de software; D04 – Product backlog e historias de usuario; D05 – Prototipos de media fidelidad y evaluación UX/UI |
| **Herramientas**             | Modelo C4, plantilla ADR, draw.io (fuentes .drawio), exportación PNG, Word y PDF                                                                                                                              |
| **Código del documento**     | D06 – Documento de arquitectura · Versión 1.0                                                                                                                                                                 |

### 1.1. Control de versiones

| **Versión** | **Fecha**  | **Autor**            | **Descripción**                                                                                                                                                                                           |
|-------------|------------|----------------------|-----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| 1.0         | 16/12/2026 | Adler Omonte Sánchez | Versión inicial: drivers de arquitectura, vistas C4 de contexto, contenedores y componentes, despliegue, sincronización sin conexión, notificaciones, seguridad, 17 ADR, trazabilidad y riesgos técnicos. |

## 2. INTRODUCCIÓN

### 2.1. Propósito

El presente documento corresponde al entregable D06 del proyecto. Describe la arquitectura del sistema web de gestión de requerimientos y despachos entre la unidad minera y la oficina administrativa de CONSMIN: cómo se divide en partes, cómo se comunican, dónde se ejecuta y por qué se tomó cada decisión técnica. Sirve de guía para construir el sistema en los sprints S0 a S5 definidos en el D04 y para evaluar después si lo construido respeta lo acordado.

### 2.2. Alcance

Se documenta la arquitectura de la versión 1.0 del sistema, que cubre las 10 historias de usuario y las 3 historias técnicas del D04 y los requerimientos RF01–RF54 y RNF01–RNF22 del D03. La arquitectura se describe con el modelo C4 en sus niveles de contexto, contenedores y componentes, complementado con las vistas de datos, despliegue, sincronización sin conexión y notificaciones. Las decisiones se registran como ADR (Architecture Decision Records).

### 2.3. Referencias

- D03 – Especificación de requerimientos de software, versión 1.0 (RF01–RF54, RNF01–RNF22, reglas de negocio).
- D04 – Product backlog e historias de usuario, versión final (10 historias de usuario, 3 historias técnicas, 188 puntos).
- D05 – Prototipos de media fidelidad y evaluación heurística de UX/UI, versión 1.0.
- Brown, S. The C4 model for visualising software architecture. https://c4model.com
- Nygard, M. (2011). Documenting Architecture Decisions (plantilla ADR).
- ISO/IEC/IEEE 42010:2022. Software, systems and enterprise – Architecture description.
- IETF RFC 8030 (Generic Event Delivery Using HTTP Push) y RFC 8292 (VAPID para Web Push).
- Ley N.º 29733, Ley de Protección de Datos Personales (Perú), y su reglamento.

### 2.4. Convenciones

Cada decisión tiene uno de dos estados. **Aceptada**: la decisión ya consta en los documentos D03 a D05 o en el modelo de datos del proyecto, y este documento la detalla. **Propuesta – pendiente de confirmar por el usuario**: la decisión no figura en esos documentos; aquí se recomienda una opción, se muestran las alternativas evaluadas y se deja para que el responsable del proyecto y la Gerencia la confirmen. Las propuestas priorizan servicios gratuitos o de bajo costo. Los precios citados se consultaron en las páginas oficiales de cada proveedor entre el 15 y el 16 de diciembre de 2026 y pueden cambiar.

## 3. OBJETIVOS Y ALCANCE DE LA ARQUITECTURA

### 3.1. Objetivos

- Que ningún pedido registrado en la unidad minera se pierda ni se duplique, aunque la señal de Starlink se corte (RNF06, RF08).
- Que la oficina se entere de cada pedido y la mina de cada despacho mediante notificaciones en el celular, con una bandeja interna de respaldo (RF41–RF43, RNF15).
- Que cada cambio quede registrado en una auditoría que no se pueda modificar (RNF12).
- Que el sistema funcione las 24 horas con disponibilidad de al menos 99 % mensual y con respaldo diario restaurable (RNF07, RNF08).
- Que el mismo código se ejecute en la PC del desarrollador y en la nube cambiando solo variables de entorno (RNF16).
- Que la solución sea sencilla de construir y mantener por una sola persona y tenga un costo mensual bajo.

### 3.2. Fuera de alcance

- Aplicación nativa para Android o iOS: el sistema es una aplicación web progresiva (PWA).
- Trabajo completo sin conexión: sin señal solo se registran borradores de pedidos (RF08); las demás operaciones requieren conexión.
- Pesaje de carga y control de inventario de almacén (RNF18).
- Alta disponibilidad con varios servidores o balanceo de carga: no se justifica para 16 usuarios.
- Integración con sistemas contables o de facturación.

## 4. DRIVERS DE ARQUITECTURA

Los drivers son los requisitos y condiciones que más influyen en la forma del sistema. Se tomaron del D03 (requerimientos no funcionales y reglas), del D02 (situación de la empresa) y del D04 (plan de sprints).

### 4.1. Restricciones

| **ID** | **Restricción**                                                                                                 | **Origen**                 | **Efecto en la arquitectura**                                                              |
|--------|-----------------------------------------------------------------------------------------------------------------|----------------------------|--------------------------------------------------------------------------------------------|
| C01    | La unidad minera tiene internet satelital Starlink con cortes ocasionales.                                      | D02, D03 RF08              | Borradores locales e envío idempotente al volver la señal.                                 |
| C02    | Unos 10 usuarios en la mina con celulares Android y 5 a 6 en la oficina con iPhone y PC.                        | D03                        | Interfaz web adaptable y PWA; carga muy baja en el servidor.                               |
| C03    | Tecnologías definidas: Angular, Django con Django REST Framework y PostgreSQL.                                  | D01, D03 RNF19             | Monolito modular con SPA y API REST.                                                       |
| C04    | La base de datos debe ser compatible con la de la tesis LogisticaMinera (usuario y rol en el esquema public).   | D03 RNF17, modelo de datos | Esquema propio «pedidos» y tablas de public sin migraciones.                               |
| C05    | Presupuesto bajo y preferencia por servicios gratuitos o de bajo costo.                                         | Gerencia                   | Un solo servidor virtual pequeño; servicios externos en planes gratuitos donde sea seguro. |
| C06    | Un solo desarrollador y plazo de ocho semanas (30/11/2026 – 29/01/2027).                                        | D04                        | Tecnologías conocidas, sin colas de mensajes ni microservicios.                            |
| C07    | Las notificaciones en iPhone solo funcionan si la PWA se agrega a la pantalla de inicio (iOS 16.4 o posterior). | D03 RNF15                  | Bandeja interna obligatoria y guía de instalación.                                         |
| C08    | Datos personales de conductores y usuarios.                                                                     | D03 RNF13, Ley 29733       | Acceso restringido por perfil, HTTPS y registro de accesos.                                |

### 4.2. Atributos de calidad

La siguiente tabla convierte los requerimientos no funcionales en escenarios medibles y señala la táctica que los atiende y el ADR que la registra.

| **RNF**      | **Escenario medible**                                                                                                                                          | **Táctica de arquitectura**                                                                                                   | **ADR**        |
|--------------|----------------------------------------------------------------------------------------------------------------------------------------------------------------|-------------------------------------------------------------------------------------------------------------------------------|----------------|
| RNF01, RNF02 | Un usuario de mina registra un pedido de 5 ítems en menos de 3 minutos, con 3 campos obligatorios como máximo.                                                 | Formularios reactivos con valores sugeridos; carga diferida de módulos.                                                       | ADR-03         |
| RNF04, RNF05 | El 95 % de los listados responde en menos de 3 s con Starlink; las fotos pesan 1 MB o menos.                                                                   | Paginación en el servidor, compresión gzip en Nginx, fotos comprimidas en el navegador, caché de la app en el service worker. | ADR-03, ADR-16 |
| RNF06        | Un pedido registrado sin señal llega una sola vez al servidor, aunque el envío se repita.                                                                      | Borrador en IndexedDB con uuid_cliente; restricción única en la base; respuesta idempotente.                                  | ADR-05         |
| RNF07        | Tras perder el servidor se restaura la información del día anterior en menos de 4 horas.                                                                       | Respaldo diario con pg_dump, copia fuera del servidor y prueba de restauración mensual.                                       | ADR-14         |
| RNF08        | Disponibilidad de al menos 99 % mensual (unas 7 horas de caída como máximo); el servicio no se suspende por inactividad.                                       | Servidor virtual siempre encendido, reinicio automático de contenedores y monitoreo externo.                                  | ADR-12, ADR-13 |
| RNF09–RNF11  | Ninguna petición viaja sin cifrar; ninguna contraseña se guarda en texto plano; un usuario no puede ejecutar una acción de otro perfil aunque manipule la URL. | HTTPS con Let's Encrypt, hash de contraseñas de Django, permisos verificados en la API.                                       | ADR-09, ADR-10 |
| RNF12        | Ningún usuario, ni siquiera el administrador, puede editar o borrar un evento de auditoría.                                                                    | Tabla solo de inserción, escrita en la misma transacción y protegida con permisos de base de datos.                           | ADR-07         |
| RNF14, RNF15 | El sistema funciona en Chrome para Android, Safari para iPhone y navegadores de escritorio; las notificaciones llegan a ambos celulares.                       | PWA estándar, Web Push con VAPID y bandeja interna.                                                                           | ADR-03, ADR-06 |
| RNF16        | El mismo código corre en local y en la nube sin cambios.                                                                                                       | Contenedores con Docker Compose y configuración por variables de entorno.                                                     | ADR-12         |
| RNF19–RNF21  | El código sigue capas y principios SOLID, se versiona en Git y la API está documentada con OpenAPI.                                                            | Capas de Django, patrones de diseño, integración continua y esquema OpenAPI generado.                                         | ADR-02, ADR-17 |
| RNF22        | La sesión vence por inactividad y la cuenta se bloquea al quinto intento fallido.                                                                              | Sesión de servidor con vencimiento deslizante y contador de intentos.                                                         | ADR-09         |

### 4.3. Supuestos

- El volumen esperado es bajo: del orden de decenas de pedidos y despachos por día y menos de 20 usuarios conectados a la vez.
- Los celulares de la mina tienen Android 10 o posterior con Chrome actualizado; los iPhone de la oficina tienen iOS 16.4 o posterior.
- La empresa dispone de una cuenta de correo y de una cuenta de Google Drive para la copia externa de respaldos.
- El plazo de alerta por pedidos sin atender se configura en el sistema (RF50); los valores propuestos son 30 minutos para urgentes y 3 horas para regulares.

## 5. VISTA DE CONTEXTO (C4 NIVEL 1)

La vista de contexto muestra el sistema como una caja, las personas que lo usan y los sistemas externos con los que se relaciona. El conductor y el taller externo no tienen cuenta: reciben la guía de despacho o la orden de mantenimiento impresa.

![Figura 1. Diagrama de contexto del sistema (C4 nivel 1).](img/D06/figura-01-diagrama-de-contexto-del-sistema-c4-nivel-1.png)

Figura 1. Diagrama de contexto del sistema (C4 nivel 1).

*Fuente: elaboración propia – F01-contexto.drawio*

| **Elemento**                              | **Tipo**           | **Relación con el sistema**                                                                                               |
|-------------------------------------------|--------------------|---------------------------------------------------------------------------------------------------------------------------|
| Personal de unidad minera                 | Persona            | Registra pedidos (también sin señal), responde consultas, confirma recepciones y reporta fallas de equipos.               |
| Personal de oficina                       | Persona            | Lee y atiende pedidos, decide por ítem, compra, arma despachos, imprime guías y gestiona el mantenimiento.                |
| Administrador                             | Persona            | Gestiona usuarios, catálogos, plazos de alerta, auditoría y reportes.                                                     |
| Conductor y taller externo                | Persona sin cuenta | Reciben documentos impresos generados por el sistema.                                                                     |
| Servicio Web Push del navegador           | Sistema externo    | Firebase Cloud Messaging (Chrome) y Apple Push Notification service (Safari) entregan las notificaciones a los celulares. |
| Servicio de correo (SMTP)                 | Sistema externo    | Envía el enlace de recuperación de contraseña.                                                                            |
| Almacenamiento externo de respaldos       | Sistema externo    | Conserva la copia diaria de la base de datos fuera del servidor.                                                          |
| Base de datos de la tesis LogisticaMinera | Sistema existente  | Aporta las tablas usuario y rol; el sistema no las modifica con migraciones.                                              |

## 6. VISTA DE CONTENEDORES (C4 NIVEL 2)

Un contenedor, en el modelo C4, es una parte que se ejecuta por separado: una aplicación, un servicio o una base de datos. El sistema tiene tres contenedores en el navegador del usuario y cinco en el servidor.

![Figura 2. Diagrama de contenedores (C4 nivel 2).](img/D06/figura-02-diagrama-de-contenedores-c4-nivel-2.png)

Figura 2. Diagrama de contenedores (C4 nivel 2).

*Fuente: elaboración propia – F02-contenedores.drawio*

| **Contenedor**           | **Tecnología**                                  | **Responsabilidad**                                                                                 | **RNF**           |
|--------------------------|-------------------------------------------------|-----------------------------------------------------------------------------------------------------|-------------------|
| Aplicación web (SPA/PWA) | Angular, TypeScript                             | Pantallas por perfil, validación de formularios, navegación, consumo de la API.                     | RNF01, 02, 14     |
| Service worker           | Angular Service Worker + script propio          | Caché de la aplicación para abrir rápido, envío de borradores en segundo plano y recepción de push. | RNF05, 06, 15     |
| Almacén local            | IndexedDB                                       | Borradores de pedidos con uuid_cliente y fotos comprimidas, hasta que el servidor confirme.         | RNF06             |
| Servidor web             | Nginx                                           | Termina HTTPS, sirve los archivos de la SPA, comprime respuestas y reenvía /api a Gunicorn.         | RNF05, 09         |
| API REST                 | Django 5.2 LTS, Django REST Framework, Gunicorn | Reglas de negocio, permisos, transacciones, auditoría, notificaciones y documentación OpenAPI.      | RNF11, 12, 19, 21 |
| Tareas programadas       | cron + comandos de gestión de Django            | Alertas por plazo cada 5 minutos, reintento de push pendientes y respaldo diario.                   | RNF07, RF43       |
| Base de datos            | PostgreSQL 16                                   | Datos del esquema «pedidos» y tablas usuario y rol de la tesis.                                     | RNF12, 17         |
| Archivos de fotos        | Volumen del servidor                            | Fotos de ítems, recepciones y fallas, servidas solo a usuarios autenticados.                        | RNF05             |

## 7. COMPONENTES DEL BACKEND (C4 NIVEL 3)

La API se organiza en capas. Cada capa solo llama a la de abajo, de modo que las reglas de negocio no dependen de la forma en que llegan las peticiones ni de cómo se guardan los datos (principios de responsabilidad única e inversión de dependencias de SOLID, RNF19).

![Figura 3. Componentes de la API REST en Django (C4 nivel 3).](img/D06/figura-03-componentes-de-la-api-rest-en-django-c4-nivel-3.png)

Figura 3. Componentes de la API REST en Django (C4 nivel 3).

*Fuente: elaboración propia – F03-componentes-backend.drawio*

### 7.1. Capas

| **Capa**                 | **Contenido**                                                                                                        | **Regla**                                                                     |
|--------------------------|----------------------------------------------------------------------------------------------------------------------|-------------------------------------------------------------------------------|
| Presentación             | ViewSets y rutas de DRF por módulo, serializadores, permisos, autenticación, esquema OpenAPI.                        | No contiene reglas de negocio; valida formato y delega en un servicio.        |
| Servicios (casos de uso) | Un servicio por módulo: pedidos, atención, despachos, mantenimiento, reportes, notificaciones, usuarios y catálogos. | Abre la transacción, aplica la regla, registra auditoría y publica el evento. |
| Dominio y transversales  | Máquinas de estado, estrategias de decisión, generador de códigos, eventos, auditoría y notificaciones.              | Código sin dependencia de HTTP; probado con pruebas unitarias.                |
| Acceso a datos           | Repositorios y modelos ORM; configuración por variables de entorno.                                                  | Solo esta capa arma consultas; usa select_for_update y el campo version.      |

### 7.2. Patrones de diseño

| **Patrón**      | **Dónde se aplica**                                                                          | **Beneficio**                                                                 |
|-----------------|----------------------------------------------------------------------------------------------|-------------------------------------------------------------------------------|
| Service Layer   | Servicios por módulo llamados desde las vistas.                                              | Las reglas quedan en un solo lugar y se prueban sin HTTP.                     |
| Repository      | Consultas de pedidos, despachos y órdenes.                                                   | Consultas reutilizables y fáciles de optimizar.                               |
| State           | Estados de ítem, pedido, despacho y orden de mantenimiento.                                  | Impide transiciones no permitidas (por ejemplo, recibir un despacho anulado). |
| Strategy        | Decisiones de atención: Comprar, Stock, Parcial, Reemplazo, Postergar, Consultar, No enviar. | Agregar una decisión no obliga a cambiar las demás (abierto/cerrado).         |
| Template Method | Plantilla común de caso de uso: validar → aplicar → auditar → publicar → notificar.          | Ningún caso de uso olvida la auditoría o la notificación.                     |
| Observer        | Eventos de dominio con suscriptores de auditoría y notificación.                             | Los servicios no conocen a quién se notifica.                                 |
| Factory         | Códigos PED-, DES-, MAN-AAAA-NNNNN y mensajes de notificación por tipo de evento.            | Formato uniforme y correlativos sin huecos ni duplicados.                     |

### 7.3. Estructura de carpetas

| **Carpeta**                          | **Contenido**                                                                                                                                                                                              |
|--------------------------------------|------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| backend/config/                      | settings por entorno, urls, wsgi; lectura de variables de entorno.                                                                                                                                         |
| backend/apps/\<módulo\>/             | models.py, repositories.py, services.py, serializers.py, views.py, permissions.py, tests/ (módulos: cuentas, catalogos, pedidos, atencion, despachos, mantenimiento, notificaciones, auditoria, reportes). |
| backend/core/                        | Plantilla de caso de uso, eventos de dominio, máquinas de estado, generador de códigos, utilidades de fecha (America/Lima).                                                                                |
| backend/apps/\*/management/commands/ | Comandos para cron: alertas_por_plazo, reintentar_push, respaldar_bd.                                                                                                                                      |

### 7.4. Convenciones de la API

- Rutas REST en español y en plural bajo /api/v1/ (por ejemplo, /api/v1/pedidos/, /api/v1/despachos/{id}/confirmar-salida/).
- Las acciones de negocio que cambian estado se exponen como acciones POST con nombre (confirmar-salida, anular, decidir) y no como un PATCH libre del campo estado.
- Paginación por página con 20 registros por defecto; filtros y búsqueda en el servidor.
- Errores con códigos HTTP estándar: 400 validación, 401 sesión vencida, 403 sin permiso, 404 no existe, 409 conflicto de versión; cuerpo JSON con un mensaje en español.
- Fechas en ISO 8601 con zona horaria; el servidor guarda timestamptz y presenta la hora de America/Lima.
- Esquema OpenAPI 3 generado con drf-spectacular y publicado en /api/docs/ solo para el administrador (RNF21).

## 8. COMPONENTES DEL FRONTEND (C4 NIVEL 3)

La aplicación Angular se divide en un núcleo que se carga una sola vez, módulos de funcionalidad que se descargan cuando el usuario entra a ellos, componentes compartidos, servicios de datos y una capa de soporte sin conexión y notificaciones.

![Figura 4. Componentes de la aplicación web Angular (C4 nivel 3).](img/D06/figura-04-componentes-de-la-aplicacion-web-angular-c4-nivel-3.png)

Figura 4. Componentes de la aplicación web Angular (C4 nivel 3).

*Fuente: elaboración propia – F04-componentes-frontend.drawio*

### 8.1. Módulos y rutas

| **Módulo**           | **Rutas principales**                                                    | **Perfiles**  | **HU**     |
|----------------------|--------------------------------------------------------------------------|---------------|------------|
| Pedidos              | /inicio, /nuevo, /borradores, /pedidos, /pedidos/:codigo                 | Mina, Oficina | HU02, HU03 |
| Atención             | /bandeja, /compras, /noenviados                                          | Oficina       | HU04       |
| Despachos            | /despachos, /despachos/nuevo, /despachos/:codigo, /recepcion, /vehiculos | Oficina, Mina | HU05, HU06 |
| Mantenimiento        | /mantenimiento, /mantenimiento/reportar, /mantenimiento/:codigo          | Mina, Oficina | HU07       |
| Catálogos y usuarios | /usuarios, /catalogos, /parametros                                       | Administrador | HU01       |
| Reportes y bandeja   | /notificaciones, /buscar, /reportes, /auditoria                          | Según perfil  | HU08–HU10  |

### 8.2. Guards e interceptores

- **Guard de sesión:** redirige al inicio de sesión si no hay sesión activa.
- **Guard de perfil:** oculta las rutas que el perfil no puede usar. Es solo una ayuda de navegación: la API vuelve a verificar el permiso en cada petición (ADR-10).
- **Interceptor de credenciales:** envía la cookie de sesión y el encabezado X-CSRFToken en cada petición que modifica datos.
- **Interceptor de errores:** ante 401 lleva al inicio de sesión sin perder el borrador; ante 403 muestra «No tiene permiso»; ante 409 recarga el registro y avisa que otro usuario lo cambió.
- **Interceptor de conexión:** si no hay red, no intenta la petición y muestra el aviso «Sin conexión»; en la pantalla de pedido ofrece guardar el borrador.

### 8.3. Servicio de datos genérico

Un servicio base abstracto implementa listar, obtener, crear, actualizar y dar de baja con paginación. Los servicios de cada recurso heredan de él y solo agregan sus acciones propias, lo que evita repetir código (RNF19). Las interfaces TypeScript se escriben a partir del esquema OpenAPI para que el frontend y la API usen los mismos nombres de campos.

### 8.4. Service worker e IndexedDB

- Se usa el service worker de Angular para guardar en caché los archivos de la aplicación, de modo que abra aunque la señal sea débil.
- Un script propio importa el service worker de Angular y agrega los eventos sync (Background Sync) y push.
- IndexedDB guarda solo borradores de pedidos con su uuid_cliente, la fecha y hora del dispositivo y las fotos comprimidas. No se guardan copias de otros datos del servidor, para evitar información desactualizada.
- Al iniciar, la aplicación pide almacenamiento persistente (navigator.storage.persist) para que el navegador no borre los borradores por falta de espacio.

## 9. VISTA DE DATOS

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

## 10. VISTA DE DESPLIEGUE

El sistema se despliega en un solo servidor virtual Linux con Docker Compose. La misma definición de contenedores se usa en la PC del desarrollador, de modo que lo probado en local es lo que se publica (RNF16).

![Figura 5. Diagrama de despliegue: producción y entorno local.](img/D06/figura-05-diagrama-de-despliegue-produccion-y-entorno-local.png)

Figura 5. Diagrama de despliegue: producción y entorno local.

*Fuente: elaboración propia – F05-despliegue.drawio*

### 10.1. Entornos

| **Entorno**        | **Dónde**                                                            | **Uso**                                                                                         | **Datos**                                 |
|--------------------|----------------------------------------------------------------------|-------------------------------------------------------------------------------------------------|-------------------------------------------|
| Local              | PC del desarrollador con Docker Compose                              | Desarrollo y pruebas de cada sprint.                                                            | Datos de prueba generados por un comando. |
| Pruebas en la nube | Servidor de producción con otro subdominio, o plan gratuito temporal | Prueba temprana de despliegue en el Sprint 1 (riesgo R02 de la planificación) y demostraciones. | Datos de prueba.                          |
| Producción         | Servidor virtual del proveedor elegido                               | Uso real desde el 25/01/2027.                                                                   | Datos reales con respaldo diario.         |

### 10.2. Servidor requerido

Por el volumen previsto, basta un servidor con 1 a 2 vCPU, 2 GB de memoria como mínimo, 25 GB de disco SSD, Ubuntu 24.04 LTS, IP pública fija y facturación mensual. Se reserva memoria de intercambio (swap) de 2 GB. El servidor no debe suspenderse por inactividad, porque las alertas por plazo (RF43) y el respaldo diario dependen de tareas programadas.

### 10.3. Comparación de proveedores (pendiente de confirmar por el usuario)

| **Opción**                                           | **Características y precio consultado**                                                                                                                                                  | **Evaluación**                                                                                                                               |
|------------------------------------------------------|------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|----------------------------------------------------------------------------------------------------------------------------------------------|
| DigitalOcean – Droplet Basic                         | 1 GiB de memoria por US\$6 al mes o 2 GiB por US\$12 al mes. Respaldos automáticos del proveedor: 20 % (semanal) o 30 % (diario) adicional.                                              | **Recomendada:** plan de 2 GiB en una región de Estados Unidos, por menor latencia desde Perú y facturación sencilla.                        |
| Hetzner Cloud – CX23                                 | 2 vCPU, 4 GB, 40 GB y 20 TB de tráfico por €5,99 al mes sin impuestos. Solo en centros de datos de Europa.                                                                               | Mejor precio por recurso, pero mayor latencia desde Perú y la página lo mostraba sin disponibilidad al consultarse.                          |
| Oracle Cloud – Always Free                           | Máquinas virtuales gratuitas (hasta 2 OCPU y 12 GB en Arm). Oracle puede recuperar instancias ociosas cuando el uso de CPU, red y memoria se mantiene por debajo de 20 % durante 7 días. | Útil para la prueba del Sprint 1; no se recomienda para producción porque el bajo uso del sistema podría hacer que se recupere la instancia. |
| Render – plan gratuito                               | El servicio web se suspende tras 15 minutos sin tráfico y tarda cerca de un minuto en volver; la base de datos gratuita vence a los 30 días; sin tareas programadas.                     | Descartada: no cumple RNF07, RNF08 ni RF43 (ya señalado en el D03).                                                                          |
| Supabase o Neon – plan gratuito (solo base de datos) | PostgreSQL gestionado gratuito con límites de almacenamiento; el proyecto gratuito de Supabase se pausa tras un periodo de inactividad.                                                  | No resuelve el servidor de la API; agrega latencia y otro punto de falla.                                                                    |

*Costo estimado de la opción recomendada: US\$12 al mes por el servidor y entre US\$10 y US\$15 al año por un dominio .com, es decir, alrededor de US\$160 al año. Si se prioriza el menor costo, el plan de 1 GiB (US\$6 al mes) es viable con swap y un ajuste conservador de Gunicorn y PostgreSQL, con menos margen.*

### 10.4. Integración y despliegue continuos

- El código se aloja en un repositorio de GitHub con ramas por historia y solicitudes de cambio (RNF20).
- GitHub Actions ejecuta en cada envío las pruebas del backend (pytest-django), las del frontend y el análisis de estilo.
- Al etiquetar una versión (v0.1.0 a v1.0.0, según el D04), una tarea se conecta por SSH al servidor, descarga la versión, construye las imágenes, aplica migraciones del esquema «pedidos» y reinicia los contenedores.
- Las claves (contraseña de base de datos, claves VAPID, SMTP, secreto de Django) viven solo en el archivo .env del servidor y en los secretos de GitHub; nunca en el repositorio.

### 10.5. Respaldos y restauración

- Cada día a las 02:00 (hora de Lima) la tarea de respaldo ejecuta pg_dump en formato comprimido y guarda una copia local de 7 días.
- La copia se cifra y se sube a un almacenamiento externo; se conservan 30 copias diarias y 12 mensuales.
- Las fotos del volumen media se copian de forma incremental al mismo destino.
- Una vez al mes se restaura el último respaldo en el entorno local y se registra el resultado (RNF07). Objetivo de punto de recuperación: 24 horas; objetivo de tiempo de recuperación: 4 horas.

### 10.6. Monitoreo

- Un servicio externo gratuito de monitoreo consulta /api/salud/ cada 5 minutos y envía un correo si el sistema no responde.
- Los contenedores se reinician solos si fallan (política restart: unless-stopped).
- Los registros de Nginx y de Django se rotan para no llenar el disco; la tarea diaria avisa si el disco supera el 80 %.

## 11. VISTA DE SINCRONIZACIÓN SIN CONEXIÓN

Esta vista describe cómo se registra un pedido en la unidad minera cuando no hay señal y cómo llega una sola vez al servidor cuando la señal vuelve (RF08, RNF06).

![Figura 6. Secuencia del envío idempotente de un pedido registrado sin señal.](img/D06/figura-06-secuencia-del-envio-idempotente-de-un-pedido-regist.png)

Figura 6. Secuencia del envío idempotente de un pedido registrado sin señal.

*Fuente: elaboración propia – F06-secuencia-offline.drawio*

### 11.1. Reglas

- Solo se guardan sin conexión los pedidos nuevos (borradores). Atender, despachar, recibir o anular requiere conexión, porque dependen del estado actual en el servidor.
- El uuid_cliente se genera en el celular al crear el borrador y no cambia en los reintentos.
- El servidor responde 201 la primera vez y 200 con el mismo pedido si el uuid_cliente ya existe; nunca crea un segundo pedido.
- Para enviar desde el service worker, primero se pide un token CSRF a /api/v1/sesion/csrf/ y luego se hace el POST con la cookie de sesión.
- El borrador se borra del celular solo después de una respuesta 200 o 201. Ante 401 se conserva y se pide iniciar sesión; ante 400 queda marcado para que el usuario lo corrija.
- Sin Background Sync (Safari en iPhone), el mismo envío se ejecuta al abrir la aplicación o al detectar el evento «online».

## 12. VISTA DE NOTIFICACIONES

Esta vista describe cómo un cambio de estado se convierte en una notificación en el celular, cómo se evita que dos usuarios cambien el mismo registro a la vez y qué pasa si el push falla.

![Figura 7. Secuencia de un cambio de estado con auditoría, notificación y control de concurrencia.](img/D06/figura-07-secuencia-de-un-cambio-de-estado-con-auditoria-noti.png)

Figura 7. Secuencia de un cambio de estado con auditoría, notificación y control de concurrencia.

*Fuente: elaboración propia – F07-secuencia-notificaciones.drawio*

### 12.1. Reglas

- Cada notificación se guarda primero en la tabla notificacion (bandeja interna, RF42) y después se envía por Web Push. Si el push falla, el usuario la ve al abrir la aplicación.
- El envío push ocurre solo después de confirmar la transacción (transaction.on_commit), para no avisar de un cambio que se revirtió.
- Las claves VAPID se generan una vez por entorno; el navegador registra su suscripción en suscripcion_push (endpoint y claves) al aceptar el permiso.
- Respuestas 404 o 410 del servicio push desactivan la suscripción; otros errores dejan la notificación pendiente y la tarea programada la reintenta cada 5 minutos, hasta 3 veces.
- En iPhone el usuario debe agregar la aplicación a la pantalla de inicio desde Safari; la pantalla de notificaciones explica cómo hacerlo (RNF15).
- No se usan WebSocket: las pantallas abiertas consultan la bandeja cada 60 segundos solo mientras están visibles.

## 13. SEGURIDAD

| **Amenaza o necesidad**            | **Control**                                                                                                                                              | **RNF**   |
|------------------------------------|----------------------------------------------------------------------------------------------------------------------------------------------------------|-----------|
| Robo de datos en tránsito          | HTTPS obligatorio con Let's Encrypt, redirección de HTTP a HTTPS y encabezado HSTS.                                                                      | RNF09     |
| Robo de contraseñas                | Hash PBKDF2 de Django (o Argon2), política de longitud mínima, recuperación por enlace de un solo uso con vencimiento de 1 hora.                         | RNF10     |
| Ataque de fuerza bruta             | Bloqueo de la cuenta al quinto intento fallido; desbloqueo por el administrador o tras 30 minutos.                                                       | RNF22     |
| Sesión abandonada en un celular    | Cookie de sesión httpOnly, Secure y SameSite=Lax; vencimiento por inactividad configurable (propuesto: 8 horas en celular de mina por el uso en turnos). | RNF22     |
| Acceso a funciones de otro perfil  | Permisos de DRF por perfil y por objeto en cada vista; los guards de Angular no se consideran control de seguridad.                                      | RNF11     |
| Falsificación de peticiones (CSRF) | Token CSRF de Django en todas las peticiones que modifican datos.                                                                                        | RNF09     |
| Inyección SQL y XSS                | ORM con consultas parametrizadas; plantillas de Angular que escapan el contenido; política de seguridad de contenido en Nginx.                           | RNF19     |
| Archivos maliciosos                | Solo imágenes JPEG, PNG o WebP de hasta 1 MB, verificadas en el servidor y servidas sin ejecución.                                                       | RNF05     |
| Alteración del historial           | Auditoría solo de inserción, protegida con permisos de base de datos.                                                                                    | RNF12     |
| Datos personales de conductores    | Visibles solo para Oficina y Administrador; registro de consulta y baja lógica; aviso de privacidad.                                                     | RNF13     |
| Exposición del servidor            | Firewall con solo los puertos 22, 80 y 443; SSH con llave y sin contraseña; PostgreSQL sin puerto público; actualizaciones automáticas de seguridad.     | RNF08, 09 |
| Pérdida de claves                  | Secretos solo en variables de entorno y en los secretos de GitHub; rotación si una persona deja el proyecto.                                             | RNF16     |

## 14. REGISTRO DE DECISIONES DE ARQUITECTURA (ADR)

Cada ADR registra el contexto que obligó a decidir, la decisión, las alternativas evaluadas y sus consecuencias. Las decisiones aceptadas ya constan en los documentos anteriores; las propuestas esperan la confirmación del usuario.

### 14.1. Índice de decisiones

| **ADR** | **Decisión**                                                                                   | **Estado**            |
|---------|------------------------------------------------------------------------------------------------|-----------------------|
| ADR-01  | Estilo de arquitectura: monolito modular con SPA, API REST y base de datos                     | Aceptada              |
| ADR-02  | Backend con Django 5.2 LTS y Django REST Framework organizado en capas y patrones              | Aceptada              |
| ADR-03  | Frontend Angular como SPA/PWA con módulos por funcionalidad y carga diferida                   | Aceptada              |
| ADR-04  | PostgreSQL 16 con esquema propio «pedidos», compatible con la base de la tesis                 | Aceptada              |
| ADR-05  | Trabajo sin conexión limitado a borradores en IndexedDB con envío idempotente por uuid_cliente | Aceptada              |
| ADR-06  | Notificaciones con Web Push (VAPID) y bandeja interna, sin WebSocket                           | Aceptada              |
| ADR-07  | Auditoría solo de inserción, escrita en la misma transacción y protegida en la base            | Aceptada              |
| ADR-08  | Control de concurrencia optimista con campo version                                            | Aceptada              |
| ADR-09  | Autenticación con sesión de Django en cookie httpOnly, CSRF y bloqueo por intentos             | Propuesta – pendiente |
| ADR-10  | Autorización por perfil verificada siempre en el servidor                                      | Aceptada              |
| ADR-11  | Tareas programadas con cron y comandos de gestión de Django                                    | Propuesta – pendiente |
| ADR-12  | Contenedores con Docker Compose idénticos en local y en producción                             | Propuesta – pendiente |
| ADR-13  | Hospedaje en un servidor virtual (VPS) de bajo costo                                           | Propuesta – pendiente |
| ADR-14  | Respaldo diario con pg_dump, copia cifrada fuera del servidor y prueba de restauración         | Propuesta – pendiente |
| ADR-15  | Correo de recuperación de contraseña por SMTP de un servicio transaccional                     | Propuesta – pendiente |
| ADR-16  | Fotos comprimidas en el navegador y guardadas en un volumen del servidor                       | Aceptada              |
| ADR-17  | Calidad y documentación: OpenAPI con drf-spectacular y CI con GitHub Actions                   | Propuesta – pendiente |

### 14.2. ADR-01 – Estilo de arquitectura: monolito modular con SPA, API REST y base de datos

| **Estado**                 | Aceptada                                                                                                                                                                                                                   |
|----------------------------|----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| **Contexto**               | Un solo desarrollador, 16 usuarios y ocho semanas de plazo (C02, C06). Se necesitan límites claros entre módulos sin la complejidad de operar varios servicios.                                                            |
| **Decisión**               | Una aplicación Angular que consume una única API Django dividida en módulos (apps) con fronteras definidas, y una sola base de datos PostgreSQL.                                                                           |
| **Alternativas evaluadas** | Microservicios por módulo: más despliegues, red y trazas que mantener sin beneficio a esta escala. Aplicación Django con plantillas del servidor: no permite PWA con trabajo sin conexión ni separa la interfaz de la API. |
| **Consecuencias**          | Despliegue simple y transacciones locales; los módulos podrían separarse más adelante si el sistema crece. Todo el sistema depende de un solo servidor (ver ADR-13 y ADR-14).                                              |
| **Requerimientos**         | RNF19                                                                                                                                                                                                                      |
| **Historias**              | Todas                                                                                                                                                                                                                      |

### 14.3. ADR-02 – Backend con Django 5.2 LTS y Django REST Framework organizado en capas y patrones

| **Estado**                 | Aceptada                                                                                                                                                                                                    |
|----------------------------|-------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| **Contexto**               | El D03 fija Django y PostgreSQL y exige capas, principios SOLID y pruebas (RNF19).                                                                                                                          |
| **Decisión**               | Django 5.2 LTS (soporte hasta abril de 2028) con DRF; capas de presentación, servicios, dominio y acceso a datos; patrones Service Layer, Repository, State, Strategy, Template Method, Observer y Factory. |
| **Alternativas evaluadas** | FastAPI: más ligero, pero sin administración, sesiones ni ORM integrados. Django sin DRF: más código propio para serializar, paginar y documentar.                                                          |
| **Consecuencias**          | Reglas de negocio aisladas y probadas; algo más de código por la separación en capas.                                                                                                                       |
| **Requerimientos**         | RNF19, RNF21                                                                                                                                                                                                |
| **Historias**              | HU01–HU10                                                                                                                                                                                                   |

### 14.4. ADR-03 – Frontend Angular como SPA/PWA con módulos por funcionalidad y carga diferida

| **Estado**                 | Aceptada                                                                                                                                                                                                                |
|----------------------------|-------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| **Contexto**               | Los usuarios de mina usan Android con señal limitada y los de oficina iPhone y PC (C02). Se requiere instalar la aplicación y recibir push sin tiendas de aplicaciones.                                                 |
| **Decisión**               | Angular en su versión estable vigente al iniciar el Sprint 0, como PWA; módulos de funcionalidad con carga diferida, componentes de presentación, formularios reactivos, guards, interceptores y un servicio CRUD base. |
| **Alternativas evaluadas** | Aplicación nativa: dos códigos y publicación en tiendas. React o Vue: viables, pero la decisión del D01 es Angular.                                                                                                     |
| **Consecuencias**          | Una sola base de código para todos los dispositivos; en iPhone las notificaciones dependen de instalar la PWA (C07).                                                                                                    |
| **Requerimientos**         | RNF01, 02, 04, 14                                                                                                                                                                                                       |
| **Historias**              | HU02–HU10                                                                                                                                                                                                               |

### 14.5. ADR-04 – PostgreSQL 16 con esquema propio «pedidos», compatible con la base de la tesis

| **Estado**                 | Aceptada                                                                                                                                     |
|----------------------------|----------------------------------------------------------------------------------------------------------------------------------------------|
| **Contexto**               | La base debe convivir con la de la tesis LogisticaMinera sin alterar sus tablas (RNF17).                                                     |
| **Decisión**               | Esquema «pedidos» para todas las tablas nuevas; public.usuario y public.rol como modelos managed=False; convenciones de nombres de la tesis. |
| **Alternativas evaluadas** | Base separada sin relación con la tesis: duplicaría usuarios. Tablas nuevas en public: riesgo de chocar con la tesis.                        |
| **Consecuencias**          | Migraciones limitadas al esquema propio; el despliegue debe crear el esquema y los permisos.                                                 |
| **Requerimientos**         | RNF17                                                                                                                                        |
| **Historias**              | HT02                                                                                                                                         |

### 14.6. ADR-05 – Trabajo sin conexión limitado a borradores en IndexedDB con envío idempotente por uuid_cliente

| **Estado**                 | Aceptada                                                                                                                                                                                                |
|----------------------------|---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| **Contexto**               | Starlink tiene cortes y un pedido no se puede perder ni duplicar (C01, RF08, RNF06).                                                                                                                    |
| **Decisión**               | Solo los pedidos nuevos se guardan sin conexión, en IndexedDB, con uuid_cliente; el envío se repite al volver la señal (Background Sync o al abrir la app) y el servidor responde de forma idempotente. |
| **Alternativas evaluadas** | Sincronización completa de datos sin conexión (por ejemplo, PouchDB y CouchDB): conflictos difíciles de resolver y cambio de base de datos. Sin trabajo sin conexión: incumple RF08.                    |
| **Consecuencias**          | Lógica sencilla y segura; las demás operaciones exigen conexión y la interfaz debe indicarlo.                                                                                                           |
| **Requerimientos**         | RNF06, RNF01                                                                                                                                                                                            |
| **Historias**              | HU02                                                                                                                                                                                                    |

### 14.7. ADR-06 – Notificaciones con Web Push (VAPID) y bandeja interna, sin WebSocket

| **Estado**                 | Aceptada                                                                                                                                                                                                                                             |
|----------------------------|------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| **Contexto**               | La oficina debe enterarse de los pedidos y la mina de los despachos aunque la aplicación esté cerrada (RF41–RF43, RNF15).                                                                                                                            |
| **Decisión**               | Web Push estándar con claves VAPID y la biblioteca pywebpush; cada notificación se guarda en la bandeja antes de enviarse; las pantallas abiertas consultan la bandeja cada 60 segundos.                                                             |
| **Alternativas evaluadas** | WebSocket con Django Channels y Redis: solo sirve con la aplicación abierta y agrega un servidor más. Firebase Cloud Messaging directo: dependencia de Google y no cubre Safari igual. Mensajes por WhatsApp o SMS: costo y datos fuera del sistema. |
| **Consecuencias**          | Sin costo por mensaje; depende de los servicios push de Google y Apple. En iPhone requiere instalar la PWA.                                                                                                                                          |
| **Requerimientos**         | RNF15                                                                                                                                                                                                                                                |
| **Historias**              | HU08                                                                                                                                                                                                                                                 |

### 14.8. ADR-07 – Auditoría solo de inserción, escrita en la misma transacción y protegida en la base

| **Estado**                 | Aceptada                                                                                                                                                                                         |
|----------------------------|--------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| **Contexto**               | Ningún usuario debe poder alterar el historial (RNF12, HT02).                                                                                                                                    |
| **Decisión**               | Cada caso de uso inserta en evento_auditoria dentro de su transacción; el usuario de base de datos de la aplicación no tiene UPDATE ni DELETE sobre esa tabla; un disparador rechaza cambios.    |
| **Alternativas evaluadas** | Bibliotecas de historial automático (django-simple-history): guardan cambios de campos pero no el motivo de negocio y permiten borrarlos. Registro en archivos: no consultable desde el sistema. |
| **Consecuencias**          | Historial confiable y consultable (RF47); la tabla crece sin límite y requiere índices por fecha y entidad.                                                                                      |
| **Requerimientos**         | RNF12                                                                                                                                                                                            |
| **Historias**              | HU09                                                                                                                                                                                             |

### 14.9. ADR-08 – Control de concurrencia optimista con campo version

| **Estado**                 | Aceptada                                                                                                                                                                                   |
|----------------------------|--------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| **Contexto**               | Dos usuarios de oficina pueden atender el mismo pedido o despacho a la vez (RN22, CG4).                                                                                                    |
| **Decisión**               | Las entidades editables tienen un campo version; la API compara la versión recibida, rechaza con 409 si cambió y el frontend recarga el registro. Los correlativos usan SELECT FOR UPDATE. |
| **Alternativas evaluadas** | Bloqueo pesimista mientras se edita: bloqueos colgados si el usuario cierra la pantalla. Último en guardar gana: pérdida silenciosa de decisiones.                                         |
| **Consecuencias**          | Sin bloqueos largos; el usuario debe repetir su cambio en el caso poco frecuente de conflicto.                                                                                             |
| **Requerimientos**         | RNF06, RNF19                                                                                                                                                                               |
| **Historias**              | HU04, HU05                                                                                                                                                                                 |

### 14.10. ADR-09 – Autenticación con sesión de Django en cookie httpOnly, CSRF y bloqueo por intentos

| **Estado**                 | Propuesta – pendiente de confirmar por el usuario                                                                                                                                                                                      |
|----------------------------|----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| **Contexto**               | Se requiere vencimiento por inactividad, bloqueo al quinto intento y que la SPA se sirva desde el mismo dominio que la API (RNF10, RNF22).                                                                                             |
| **Decisión**               | Sesión de Django en cookie httpOnly, Secure y SameSite=Lax, con vencimiento deslizante; token CSRF; django-axes para contar intentos y bloquear; recuperación de contraseña por correo.                                                |
| **Alternativas evaluadas** | Tokens JWT (SimpleJWT) en el navegador: el token queda expuesto a scripts y su revocación y vencimiento por inactividad son más complejos. Inicio de sesión con Google: no todos los usuarios de mina tienen cuenta y no es requisito. |
| **Consecuencias**          | Más seguro y simple en el mismo dominio; el service worker debe pedir el token CSRF antes de enviar borradores.                                                                                                                        |
| **Requerimientos**         | RNF10, RNF22                                                                                                                                                                                                                           |
| **Historias**              | HU01                                                                                                                                                                                                                                   |

### 14.11. ADR-10 – Autorización por perfil verificada siempre en el servidor

| **Estado**                 | Aceptada                                                                                                        |
|----------------------------|-----------------------------------------------------------------------------------------------------------------|
| **Contexto**               | Un usuario no debe ejecutar acciones de otro perfil aunque cambie la URL o llame a la API directamente (RNF11). |
| **Decisión**               | Clases de permiso de DRF por perfil y por objeto en cada vista; los guards de Angular solo ocultan opciones.    |
| **Alternativas evaluadas** | Confiar en el menú del frontend: inseguro.                                                                      |
| **Consecuencias**          | Cada vista nueva necesita su permiso y su prueba de acceso.                                                     |
| **Requerimientos**         | RNF11                                                                                                           |
| **Historias**              | HU01–HU10                                                                                                       |

### 14.12. ADR-11 – Tareas programadas con cron y comandos de gestión de Django

| **Estado**                 | Propuesta – pendiente de confirmar por el usuario                                                                                                        |
|----------------------------|----------------------------------------------------------------------------------------------------------------------------------------------------------|
| **Contexto**               | Hay que revisar plazos cada 5 minutos (RF43), reintentar push y respaldar la base cada día.                                                              |
| **Decisión**               | Un contenedor «tareas» con cron que ejecuta comandos de Django (alertas_por_plazo, reintentar_push, respaldar_bd), registrando cada ejecución.           |
| **Alternativas evaluadas** | Celery con Redis: más contenedores y memoria para un volumen muy bajo. Tareas programadas del proveedor de nube: dependen del proveedor y suelen costar. |
| **Consecuencias**          | Simple y sin servicios extra; las tareas deben ser cortas y seguras si se ejecutan dos veces.                                                            |
| **Requerimientos**         | RNF07, RNF08                                                                                                                                             |
| **Historias**              | HU08, HT03                                                                                                                                               |

### 14.13. ADR-12 – Contenedores con Docker Compose idénticos en local y en producción

| **Estado**                 | Propuesta – pendiente de confirmar por el usuario                                                                                                                      |
|----------------------------|------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| **Contexto**               | El mismo código debe correr en local y en la nube cambiando solo variables de entorno (RNF16).                                                                         |
| **Decisión**               | Imágenes Docker para nginx, web, tareas y db, definidas en docker-compose.yml; un archivo .env por entorno; política de reinicio automático.                           |
| **Alternativas evaluadas** | Instalar todo directamente en el servidor: configuración manual difícil de repetir. Plataforma como servicio (PaaS): planes gratuitos con suspensión o de mayor costo. |
| **Consecuencias**          | Despliegue repetible; requiere conocer Docker y reservar memoria para los contenedores.                                                                                |
| **Requerimientos**         | RNF16, RNF08                                                                                                                                                           |
| **Historias**              | HT01, HT03                                                                                                                                                             |

### 14.14. ADR-13 – Hospedaje en un servidor virtual (VPS) de bajo costo

| **Estado**                 | Propuesta – pendiente de confirmar por el usuario                                                                                                                                                                     |
|----------------------------|-----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| **Contexto**               | El D03 descartó los planes gratuitos porque suspenden el servicio por inactividad, no incluyen respaldos ni tareas programadas o eliminan la base al vencer (C05).                                                    |
| **Decisión**               | Un VPS Linux con Ubuntu 24.04 LTS. Recomendado: DigitalOcean Basic de 2 GiB (US\$12 al mes) en una región de Estados Unidos. Proveedor y plan pendientes de confirmar.                                                |
| **Alternativas evaluadas** | Hetzner CX23 (€5,99 al mes, solo Europa); DigitalOcean de 1 GiB (US\$6 al mes, poco margen); Oracle Always Free (gratis, con riesgo de recuperación por inactividad); Render gratuito (descartado). Ver sección 10.3. |
| **Consecuencias**          | Costo fijo bajo y control total; la empresa asume la administración del servidor (actualizaciones, firewall, monitoreo).                                                                                              |
| **Requerimientos**         | RNF08, RNF16                                                                                                                                                                                                          |
| **Historias**              | HT03                                                                                                                                                                                                                  |

### 14.15. ADR-14 – Respaldo diario con pg_dump, copia cifrada fuera del servidor y prueba de restauración

| **Estado**                 | Propuesta – pendiente de confirmar por el usuario                                                                                                                                                                       |
|----------------------------|-------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| **Contexto**               | Se exige respaldo diario restaurable y el servidor es un punto único de falla (RNF07).                                                                                                                                  |
| **Decisión**               | pg_dump diario a las 02:00, copia local de 7 días y copia cifrada con rclone en una carpeta de Google Drive de la empresa (gratuito hasta 15 GB); restauración de prueba mensual. Destino pendiente de confirmar.       |
| **Alternativas evaluadas** | Respaldos del proveedor (20 % a 30 % adicional al precio del servidor): útiles, pero quedan en el mismo proveedor. Almacenamiento de objetos (por ejemplo, Backblaze B2 o S3): bajo costo, otra cuenta que administrar. |
| **Consecuencias**          | Recuperación ante falla del servidor; la empresa debe cuidar la cuenta de Google Drive donde quedan las copias.                                                                                                         |
| **Requerimientos**         | RNF07                                                                                                                                                                                                                   |
| **Historias**              | HT03                                                                                                                                                                                                                    |

### 14.16. ADR-15 – Correo de recuperación de contraseña por SMTP de un servicio transaccional

| **Estado**                 | Propuesta – pendiente de confirmar por el usuario                                                                                                                               |
|----------------------------|---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| **Contexto**               | Se debe enviar el enlace de recuperación de contraseña (HU01) y avisos al administrador.                                                                                        |
| **Decisión**               | Servicio de correo transaccional con plan gratuito (por ejemplo, Brevo) configurado por SMTP con TLS y un remitente del dominio de la empresa. Servicio pendiente de confirmar. |
| **Alternativas evaluadas** | Gmail con contraseña de aplicación: gratuito, pero ligado a una cuenta personal y con límites de envío. Servidor de correo propio en el VPS: los correos suelen llegar a spam.  |
| **Consecuencias**          | Volumen muy bajo, dentro de planes gratuitos; requiere configurar los registros SPF y DKIM del dominio.                                                                         |
| **Requerimientos**         | RNF10                                                                                                                                                                           |
| **Historias**              | HU01                                                                                                                                                                            |

### 14.17. ADR-16 – Fotos comprimidas en el navegador y guardadas en un volumen del servidor

| **Estado**                 | Aceptada                                                                                                                                                                     |
|----------------------------|------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| **Contexto**               | Las fotos ayudan a identificar ítems y fallas, pero la señal es limitada (RNF05) y se decidió guardarlas en el mismo servidor.                                               |
| **Decisión**               | La SPA reduce cada foto a 1 MB o menos antes de enviarla; el servidor valida el tipo y el tamaño y la guarda en el volumen media, entregándola solo a usuarios autenticados. |
| **Alternativas evaluadas** | Almacenamiento de objetos externo: otra cuenta y costo. Guardar la imagen en la base de datos: respaldos pesados.                                                            |
| **Consecuencias**          | Menos datos móviles; el disco del servidor debe vigilarse.                                                                                                                   |
| **Requerimientos**         | RNF05                                                                                                                                                                        |
| **Historias**              | HU02, HU06, HU07                                                                                                                                                             |

### 14.18. ADR-17 – Calidad y documentación: OpenAPI con drf-spectacular y CI con GitHub Actions

| **Estado**                 | Propuesta – pendiente de confirmar por el usuario                                                                                             |
|----------------------------|-----------------------------------------------------------------------------------------------------------------------------------------------|
| **Contexto**               | Se exige documentar la API (RNF21) y gestionar el código con Git y registro de incidentes (RNF20).                                            |
| **Decisión**               | Esquema OpenAPI 3 generado con drf-spectacular; repositorio en GitHub con incidencias; GitHub Actions para pruebas y despliegue por etiqueta. |
| **Alternativas evaluadas** | Documentar la API a mano: se desactualiza. GitLab CI: equivalente, pero el proyecto ya usa GitHub.                                            |
| **Consecuencias**          | Documentación siempre al día y pruebas automáticas; los minutos gratuitos de GitHub Actions bastan para este proyecto.                        |
| **Requerimientos**         | RNF19, RNF20, RNF21                                                                                                                           |
| **Historias**              | HT01                                                                                                                                          |

## 15. TRAZABILIDAD

### 15.1. Decisiones, requerimientos no funcionales e historias

| **ADR** | **RNF**             | **HU / HT**      | **Sprint**      |
|---------|---------------------|------------------|-----------------|
| ADR-01  | RNF19               | Todas            | S0              |
| ADR-02  | RNF19, RNF21        | HU01–HU10        | S0–S5           |
| ADR-03  | RNF01, 02, 04, 14   | HU02–HU10        | S0–S5           |
| ADR-04  | RNF17               | HT02             | S0              |
| ADR-05  | RNF06, RNF01        | HU02             | S1              |
| ADR-06  | RNF15               | HU08             | S2              |
| ADR-07  | RNF12               | HT02, HU09       | S0, S4          |
| ADR-08  | RNF06, RNF19        | HU04, HU05       | S2, S3          |
| ADR-09  | RNF10, RNF22        | HU01             | S1              |
| ADR-10  | RNF11               | HU01–HU10        | S1–S5           |
| ADR-11  | RNF07, RNF08        | HU08, HT03       | S2, S5          |
| ADR-12  | RNF16, RNF08        | HT01, HT03       | S0, S5          |
| ADR-13  | RNF08, RNF16        | HT03             | S1 (prueba), S5 |
| ADR-14  | RNF07               | HT03             | S5              |
| ADR-15  | RNF10               | HU01             | S1              |
| ADR-16  | RNF05               | HU02, HU06, HU07 | S1, S3, S4      |
| ADR-17  | RNF19, RNF20, RNF21 | HT01             | S0              |

### 15.2. Requerimientos no funcionales y su verificación

| **RNF**      | **Mecanismo**                          | **Cómo se verifica**                                                 |
|--------------|----------------------------------------|----------------------------------------------------------------------|
| RNF01, RNF02 | Formularios cortos y valores sugeridos | Prueba con usuario de mina cronometrada en la revisión del Sprint 1. |
| RNF04, RNF05 | Paginación, gzip, caché, fotos ≤ 1 MB  | Medición de tiempos con la red limitada del navegador (perfil 3G).   |
| RNF06        | uuid_cliente e idempotencia            | Prueba automática que envía el mismo borrador dos veces.             |
| RNF07        | pg_dump y copia externa                | Restauración mensual registrada.                                     |
| RNF08        | VPS, reinicio automático, monitoreo    | Informe mensual del servicio de monitoreo.                           |
| RNF09–RNF11  | HTTPS, hash, permisos                  | Pruebas de acceso por perfil y revisión del certificado.             |
| RNF12        | Tabla solo de inserción                | Prueba que intenta UPDATE y DELETE con el usuario de la aplicación.  |
| RNF15        | Web Push y bandeja                     | Prueba en un Android y un iPhone reales en el Sprint 2.              |
| RNF16        | Docker Compose y .env                  | Despliegue de prueba en la nube en el Sprint 1.                      |
| RNF21        | OpenAPI                                | Revisión de /api/docs/ al cerrar cada sprint.                        |
| RNF22        | Sesión y django-axes                   | Prueba automática de bloqueo al quinto intento.                      |

## 16. RIESGOS TÉCNICOS

| **ID** | **Riesgo**                                                                                                        | **Prob.** | **Impacto** | **Mitigación**                                                                                               | **ADR**        |
|--------|-------------------------------------------------------------------------------------------------------------------|-----------|-------------|--------------------------------------------------------------------------------------------------------------|----------------|
| RT01   | Las notificaciones no llegan a iPhone porque la PWA no se agregó a la pantalla de inicio o el permiso fue negado. | Alta      | Medio       | Bandeja interna, guía de instalación en la pantalla de notificaciones y verificación en la capacitación.     | ADR-06         |
| RT02   | Safari no ofrece Background Sync y el borrador espera a que se abra la aplicación.                                | Alta      | Bajo        | Envío al abrir y con el evento «online»; aviso visible de borradores pendientes.                             | ADR-05         |
| RT03   | El navegador o el usuario borra los datos y se pierden borradores no enviados.                                    | Baja      | Alto        | Almacenamiento persistente, aviso de borradores pendientes y recomendación de no borrar datos del navegador. | ADR-05         |
| RT04   | Falla del único servidor.                                                                                         | Media     | Alto        | Respaldo diario externo, restauración probada, imágenes Docker reconstruibles y monitoreo.                   | ADR-13, ADR-14 |
| RT05   | Curva de aprendizaje de service worker y Web Push (riesgo R07 de la planificación).                               | Media     | Medio       | Prueba de concepto en el Sprint 0 con un Android y un iPhone.                                                | ADR-06         |
| RT06   | Cambios en las tablas de la tesis rompen el inicio de sesión.                                                     | Baja      | Alto        | Modelos managed=False, pruebas de integración contra una copia de la base de la tesis.                       | ADR-04         |
| RT07   | Vence el certificado HTTPS y los navegadores bloquean el sistema.                                                 | Baja      | Alto        | Renovación automática y alerta del monitoreo.                                                                | ADR-12         |
| RT08   | El proveedor cambia precios o el plan gratuito usado en pruebas se suspende.                                      | Media     | Medio       | No usar planes gratuitos en producción; despliegue portable con Docker.                                      | ADR-12, ADR-13 |
| RT09   | El disco se llena por fotos, registros o respaldos locales.                                                       | Media     | Medio       | Compresión de fotos, rotación de registros, retención de 7 días y alerta al 80 %.                            | ADR-16, ADR-14 |
| RT10   | Memoria insuficiente si se elige el plan de 1 GiB.                                                                | Media     | Medio       | Swap de 2 GB, 2 procesos de Gunicorn y ajuste de PostgreSQL; subir de plan sin cambiar código.               | ADR-13         |

## 17. DECISIONES PENDIENTES DE CONFIRMAR

Las siguientes decisiones no constan en los documentos anteriores. Se presentan con una recomendación; la Gerencia y el responsable del proyecto deben confirmarlas antes del Sprint 1 para hacer la prueba temprana de despliegue.

| **N.º** | **Decisión**                                       | **Recomendación**                                                | **Alternativas**                                                          | **Costo estimado**               |
|---------|----------------------------------------------------|------------------------------------------------------------------|---------------------------------------------------------------------------|----------------------------------|
| 1       | Proveedor y plan del servidor (ADR-13)             | DigitalOcean Basic 2 GiB, región de Estados Unidos               | Hetzner CX23; DigitalOcean 1 GiB; Oracle Always Free solo para pruebas    | US\$12 al mes                    |
| 2       | Dominio                                            | Dominio .com propio de la empresa                                | Dominio .pe; subdominio gratuito (por ejemplo, DuckDNS) solo para pruebas | US\$10 a 15 al año (a verificar) |
| 3       | Destino de la copia externa de respaldos (ADR-14)  | Carpeta de Google Drive de la empresa con copia cifrada          | Respaldos del proveedor; Backblaze B2                                     | Gratuito hasta 15 GB             |
| 4       | Servicio de correo (ADR-15)                        | Servicio transaccional con plan gratuito (por ejemplo, Brevo)    | Gmail con contraseña de aplicación                                        | Gratuito                         |
| 5       | Autenticación (ADR-09)                             | Sesión de Django en cookie con CSRF                              | Tokens JWT                                                                | Sin costo                        |
| 6       | Herramientas de operación (ADR-11, ADR-12, ADR-17) | cron, Docker Compose, GitHub Actions, monitoreo externo gratuito | Celery y Redis; instalación sin contenedores                              | Sin costo                        |
| 7       | Plazos de alerta y vencimiento de sesión           | 30 min urgentes, 3 h regulares; sesión de 8 h por inactividad    | Otros valores configurables (RF50)                                        | Sin costo                        |

## 18. CONCLUSIONES

- La arquitectura es un monolito modular con una aplicación Angular instalable (PWA), una API Django REST en capas y una base PostgreSQL con esquema propio, adecuada para 16 usuarios, un solo desarrollador y un presupuesto bajo.
- Los cortes de señal de la unidad minera se atienden guardando los pedidos como borradores en el celular y enviándolos de forma idempotente, de modo que no se pierden ni se duplican.
- Las notificaciones combinan Web Push y una bandeja interna, por lo que ningún aviso depende solo del servicio push ni de que el iPhone tenga la PWA instalada.
- La auditoría solo de inserción, el control de concurrencia por versión y los permisos verificados en el servidor protegen la información frente a errores y usos indebidos.
- Se registraron 17 decisiones: 10 aceptadas, tomadas de los documentos D03 a D05, y 7 propuestas que esperan confirmación, entre ellas el proveedor del servidor, el dominio, el destino de respaldos y el servicio de correo.
- La opción recomendada de hospedaje tiene un costo aproximado de US\$160 al año y cumple la disponibilidad, los respaldos y las tareas programadas que los planes gratuitos no ofrecen.

## 19. APROBACIÓN

En señal de conformidad con la arquitectura descrita y con el compromiso de confirmar las decisiones pendientes antes del Sprint 1, firman:

- Firma: **Rubén Omonte Veramendi**, Gerente General – CONSMIN E.I.R.L.
- Firma: **Adler Clin Omonte Sánchez**, Responsable del proyecto

Huánuco, 16 de diciembre de 2026.
