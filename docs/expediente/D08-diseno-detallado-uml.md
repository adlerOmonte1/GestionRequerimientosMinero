# D08 – Diseño detallado (UML)

> **Aviso (17/12/2026).** Este documento es la copia del expediente firmado y no se edita. Hay decisiones posteriores que mandan sobre él (sistema independiente con usuarios propios y sin correo, RF22 retirado, vehículos en catálogos, decisiones del §13, §15, §17 y §11 cerradas). Detalle por documento en [pendientes](../pendientes.md#documentos-del-expediente-que-necesitan-una-versión-nueva); se consolidarán en una versión nueva.

> Fuente: versión final del expediente técnico (DOCX del 16/12/2026), convertida a Markdown sin cambiar el contenido. Las imágenes están en `img/D08/`. Si este texto y el DOCX difieren, manda el DOCX.

## 1. DATOS GENERALES DEL DOCUMENTO

| **Nombre del proyecto**      | Sistema web de gestión de requerimientos y despachos entre la unidad minera y la oficina administrativa                                                             |
|------------------------------|---------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| **Documento**                | Diseño detallado del sistema (diagramas UML de clases, secuencia y estados)                                                                                         |
| **Empresa**                  | Construcción y Minería E.I.R.L.TDEA – CONSMIN E.I.R.L.TDEA                                                                                                          |
| **Patrocinador**             | Gerencia General – Rubén Omonte Veramendi                                                                                                                           |
| **Responsable del proyecto** | Adler Clin Omonte Sánchez                                                                                                                                           |
| **Fase del proyecto**        | Diseño (30/11/2026 – 16/12/2026)                                                                                                                                    |
| **Fecha de emisión**         | Miércoles 16 de diciembre de 2026                                                                                                                                   |
| **Documentos de referencia** | D03 – Especificación de requerimientos de software; D04 – Product backlog e historias de usuario; D06 – Documento de arquitectura; D07 – Diseño de la base de datos |
| **Notación**                 | UML 2.5: diagramas de paquetes, de clases, de secuencia y de máquinas de estados                                                                                    |
| **Herramientas**             | draw.io (fuentes .drawio editables), exportación PNG, Word y PDF                                                                                                    |
| **Código del documento**     | D08 – Diseño detallado del sistema · Versión 1.0                                                                                                                    |

### 1.1. Control de versiones

| **Versión** | **Fecha**  | **Autor**            | **Descripción**                                                                                                                                                                                                                                                      |
|-------------|------------|----------------------|----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| 1.0         | 16/12/2026 | Adler Omonte Sánchez | Versión inicial: diagrama de paquetes, 6 diagramas de clases por módulo y capa, 6 diagramas de secuencia de los flujos principales, 4 diagramas de estados (ítem, pedido, orden de mantenimiento y despacho), interfaz de la API y trazabilidad con el D03 y el D04. |

## 2. INTRODUCCIÓN

### 2.1. Propósito

El presente documento corresponde al entregable D08 del proyecto. Baja la arquitectura del D06 y la base de datos del D07 al nivel de las clases que se programarán: qué clases tiene cada módulo del backend en Django y del frontend en Angular, en qué capa está cada una, qué patrón de diseño aplica, cómo colaboran en los flujos principales y qué estados recorren el ítem, el pedido, el despacho y la orden de mantenimiento. Sirve como guía para construir las historias de usuario en los sprints y para revisar que el código respete las reglas del D03.

### 2.2. Alcance

Cubre la versión 1.0 del sistema: los módulos cuentas, catálogos, pedidos, atención, despachos, mantenimiento, notificaciones, auditoría y reportes del backend, y los servicios, guards, interceptores y el trabajo sin conexión del frontend. Se incluyen 17 diagramas UML, cada uno con su archivo .drawio editable y su imagen PNG:

| **Tipo de diagrama** | **Figuras** | **Contenido**                                                                                                                                                             |
|----------------------|-------------|---------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| Paquetes             | 1           | Módulos del frontend y del backend, dependencias entre ellos y capas dentro de cada módulo                                                                                |
| Clases               | 2 a 7       | Núcleo con los patrones de diseño, pedidos y atención, despachos, mantenimiento, notificaciones con auditoría y cuentas, y frontend                                       |
| Secuencia            | 8 a 13      | Registrar un pedido, decidir la atención de un ítem, registrar un despacho, confirmar la recepción, reportar y mover una orden de mantenimiento, y las tareas programadas |
| Estados              | 14 a 17     | Ítem del pedido, estado calculado del pedido, orden de mantenimiento y despacho                                                                                           |

No forman parte de este documento el diseño de las pantallas, que está en el D05 y en el mockup de alta fidelidad, ni el detalle de las tablas, que está en el D07. Los reportes e indicadores de la HU10 solo leen las vistas del D07, por lo que se muestran como un paquete y no tienen un diagrama de clases propio.

### 2.3. Referencias

- D03 – Especificación de requerimientos de software, versión 1.0: perfiles (sección 3.3), RF01–RF54, RNF01–RNF22, reglas RN01–RN26 y estados (sección 8).
- D04 – Product backlog e historias de usuario, versión final: HU01–HU10 con sus criterios de aceptación (CA) e historias técnicas HT01–HT03.
- D05 – Mockups de media fidelidad y evaluación heurística; mockup de alta fidelidad «CONSMIN · Pedidos y despachos mina–oficina».
- D06 – Documento de arquitectura del sistema, versión 1.0: capas (§7.1), patrones (§7.2), estructura de carpetas (§7.3), convenciones de la API (§7.4), frontend (§8), sincronización sin conexión (§11), notificaciones (§12) y seguridad (§13).
- D07 – Diseño de la base de datos, versión 1.0: tablas del esquema «pedidos», funciones siguiente_correlativo y calcular_estado_pedido, vistas e índices.
- Object Management Group (2017). OMG Unified Modeling Language (UML), versión 2.5.1. https://www.omg.org/spec/UML/2.5.1/
- Gamma, E., Helm, R., Johnson, R. y Vlissides, J. (1994). Design Patterns: Elements of Reusable Object-Oriented Software. Addison-Wesley.
- Fowler, M. (2002). Patterns of Enterprise Application Architecture. Addison-Wesley (Service Layer y Repository).

### 2.4. Convenciones de los diagramas

- Los nombres de clases, métodos y atributos están en español, como el resto del sistema (RNF17); los tipos siguen la notación de Python en el backend y de TypeScript en el frontend.
- Visibilidad UML: + pública, \# protegida, - privada. Las clases y métodos abstractos van en cursiva o con la marca {abstract}.
- Los estereotipos indican el papel de la clase: «ViewSet», «serializer», «caso de uso», «repository», «model», «factory», «interface», «value object», «command».
- El color de cada clase indica su capa: verde oscuro para presentación, verde para servicios, ocre para dominio, azul para acceso a datos y gris para clases externas (Django, Django REST Framework o el navegador). Las figuras 3 a 6 llevan la leyenda de colores.
- Flechas: línea continua con triángulo hueco para herencia, línea discontinua con triángulo hueco para realización de una interfaz, línea discontinua con punta abierta para dependencia («use»), rombo hueco para agregación y línea simple para asociación.
- En los diagramas de secuencia, los marcos alt, opt y loop siguen UML 2.5; los mensajes de retorno van en línea discontinua. En los de estados, el borde grueso marca un estado final.
- Cada decisión que no consta en los documentos D03, D04, D06 o D07 se marca en el texto como «Propuesta – pendiente de confirmar por el usuario» y se reúne en la sección 11.

## 3. CRITERIOS DE DISEÑO

El diseño detallado aplica las decisiones del D06 sin cambiarlas. Esta sección resume las que más pesan en las clases.

### 3.1. Capas

| **Capa**       | **Clases típicas**                                             | **Responsabilidad**                                                               | **No debe**                   |
|----------------|----------------------------------------------------------------|-----------------------------------------------------------------------------------|-------------------------------|
| Presentación   | ViewSet, serializer, PermisoPorPerfil                          | Recibir la petición, validar el formato, comprobar el perfil y responder en JSON. | Contener reglas de negocio    |
| Servicios      | Subclases de CasoDeUso                                         | Abrir la transacción, aplicar la regla y publicar los eventos.                    | Armar consultas SQL           |
| Dominio        | Máquinas de estado, estrategias, eventos, generador de códigos | Decidir qué transición vale y qué datos exige cada decisión.                      | Depender de HTTP o de la base |
| Acceso a datos | Repositorios y modelos ORM                                     | Leer y guardar; bloquear la fila y comparar la versión (RN22).                    | Decidir estados               |

*Regla de capas (D06 §7.1): cada capa solo llama a la de abajo. Por eso una vista nunca cambia el campo estado de un modelo; siempre lo hace un caso de uso con su máquina de estados.*

### 3.2. Patrones de diseño aplicados

| **Patrón**      | **Clases**                                                                                                  | **Problema que resuelve**                                                                       | **Figura** |
|-----------------|-------------------------------------------------------------------------------------------------------------|-------------------------------------------------------------------------------------------------|------------|
| Template Method | CasoDeUso.ejecutar() con validar(), aplicar(), eventos() y despues_de_confirmar()                           | Todos los casos de uso corren en una transacción, auditan y notifican igual; ninguno lo olvida. | 2          |
| Observer        | PublicadorEventos, Suscriptor, SuscriptorAuditoria, SuscriptorNotificaciones                                | Los módulos de negocio no conocen a la auditoría ni a las notificaciones.                       | 2, 6       |
| State           | MaquinaEstados y sus subclases de ítem, orden y despacho                                                    | Una transición que el D03 no permite se rechaza con TransicionNoPermitida (409).                | 2, 14–17   |
| Strategy        | EstrategiaDecision y sus 7 decisiones (Comprar, Stock, Parcial, Reemplazo, Postergar, Consultar, No enviar) | Cada decisión valida sus propios datos; agregar una nueva no cambia las demás.                  | 3          |
| Factory         | GeneradorCodigo y FabricaMensajes                                                                           | Códigos PED, DES y MAN sin huecos ni duplicados; un mensaje por tipo de evento.                 | 2, 6       |
| Repository      | RepositorioBase\[T\] y un repositorio por agregado                                                          | Consultas reutilizables y bloqueo optimista en un solo lugar.                                   | 2–6        |
| Service Layer   | Casos de uso por módulo llamados desde los ViewSet                                                          | Las reglas se prueban sin HTTP.                                                                 | 3–6        |
| Value Object    | Responsable (usuario o tercero)                                                                             | Valida que haya exactamente uno de los dos (RF35, RN16).                                        | 5          |

### 3.3. Manejo de errores

| **Error de negocio**  | **Código HTTP** | **Cuándo ocurre**                                                                                                    | **Qué hace el frontend**           |
|-----------------------|-----------------|----------------------------------------------------------------------------------------------------------------------|------------------------------------|
| ValidacionNegocio     | 400             | Falta un dato obligatorio o se rompe una regla del D03 (por ejemplo, una cantidad enviada mayor que la de la línea). | Muestra el mensaje junto al campo. |
| SinPermiso            | 403             | El perfil del usuario no puede hacer la operación (RNF11).                                                           | Muestra un aviso.                  |
| TransicionNoPermitida | 409             | La máquina de estados no admite el evento en el estado actual.                                                       | Recarga el registro y avisa.       |
| ConflictoVersion      | 409             | Otro usuario cambió el registro después de que este lo vio (RN22).                                                   | Recarga el registro y avisa.       |

*ManejadorErrores convierte cada error de negocio en una respuesta JSON con un mensaje en español, como pide el D06 §7.4. Los errores 401 (sesión vencida) y 404 los produce Django REST Framework.*

### 3.4. Concurrencia, transacciones y eventos

- Cada caso de uso corre dentro de transaction.atomic(). Si algo falla, no queda nada a medias: ni el cambio de estado, ni el historial, ni la auditoría.
- Las operaciones que cambian un pedido, un ítem, un despacho o una orden reciben la versión que el usuario vio. El repositorio bloquea la fila (SELECT … FOR UPDATE) y compara esa versión; si no coincide, lanza ConflictoVersion (RN22, D07 columna version).
- Los eventos de dominio se publican dentro de la transacción, de modo que la auditoría y la bandeja de notificaciones se guardan junto con el cambio. El envío push se hace en despues_de_confirmar(), con transaction.on_commit(), para no avisar de algo que luego se deshizo.
- Los códigos PED, DES y MAN se piden a la función siguiente_correlativo del D07 dentro de la misma transacción; así dos usuarios a la vez nunca reciben el mismo código.

## 4. VISTA DE PAQUETES

La figura 1 muestra los paquetes del sistema. El frontend Angular se divide en un núcleo, componentes compartidos, módulos por funcionalidad y el soporte sin conexión y push. El backend Django tiene la configuración, el núcleo «core» con las clases base de los patrones y nueve apps, una por módulo del D06 §7.3. Cada app repite la misma estructura de capas.

![Figura 1. Diagrama de paquetes del frontend y del backend](img/D08/figura-01-diagrama-de-paquetes-del-frontend-y-del-backend.png)

Figura 1. Diagrama de paquetes del frontend y del backend

*Fuente: elaboración propia – F01-paquetes.drawio*

*Las apps de negocio publican eventos y no dependen de notificaciones ni de auditoría, que se suscriben a esos eventos (Observer).*

### 4.1. Dependencias entre apps

| **App**                   | **Depende de**                    | **Motivo**                                                                     |
|---------------------------|-----------------------------------|--------------------------------------------------------------------------------|
| Todas                     | core                              | Usan CasoDeUso, MaquinaEstados, RepositorioBase, errores y PermisoPorPerfil.   |
| pedidos                   | cuentas, catalogos                | El solicitante, las unidades de medida, las categorías y los ítems frecuentes. |
| atencion                  | pedidos                           | Decide sobre los ítems de un pedido y recalcula su estado.                     |
| despachos                 | atencion, mantenimiento           | Despacha ítems EN_ALMACEN y equipos con orden abierta (RF36).                  |
| mantenimiento             | catalogos                         | Tipos de equipo y talleres externos.                                           |
| reportes                  | pedidos, despachos, mantenimiento | Lee las vistas y los historiales del D07.                                      |
| notificaciones, auditoria | core                              | Se suscriben a los eventos de dominio; nadie las llama directamente.           |

## 5. DIAGRAMAS DE CLASES

Las figuras 2 a 7 muestran las clases por módulo. Cada figura incluye las clases de las cuatro capas para que se lea un módulo completo de arriba abajo: la vista que recibe la petición, el caso de uso que la atiende, las clases de dominio que aplican la regla y el repositorio con su modelo. Las clases de otros módulos aparecen como referencia con el número de la figura donde se detallan.

### 5.1. Núcleo (core)

El núcleo define las clases base que usan todos los módulos. Es la parte del diseño donde se aplican los patrones del D06 §7.2.

| **Clase**                      | **Estereotipo** | **Responsabilidad**                                                                                                                                  |
|--------------------------------|-----------------|------------------------------------------------------------------------------------------------------------------------------------------------------|
| CasoDeUso                      | abstract        | Método plantilla ejecutar(): abre la transacción, llama a validar() y aplicar(), publica los eventos y deja el envío push para después de confirmar. |
| PublicadorEventos              | —               | Entrega cada EventoDominio a los suscriptores registrados para su tipo.                                                                              |
| Suscriptor                     | interface       | Contrato manejar(evento) de la auditoría y las notificaciones.                                                                                       |
| EventoDominio                  | dataclass       | Tipo de evento, entidad, identificador, código, usuario, fecha y valores anterior y nuevo.                                                           |
| MaquinaEstados                 | abstract        | Guarda las transiciones permitidas; siguiente() devuelve el nuevo estado o lanza TransicionNoPermitida.                                              |
| GeneradorCodigo                | factory         | Arma PREFIJO-AAAA-NNNNN con el correlativo del D07 y el año en hora de Lima.                                                                         |
| HoraLima                       | —               | Fecha y hora en America/Lima para códigos, plazos y postergaciones.                                                                                  |
| RepositorioBase\[T\]           | abstract        | obtener, bloquear con versión, guardar y filtrar.                                                                                                    |
| PermisoPorPerfil               | permission      | Compara el perfil del usuario con los perfiles que admite cada acción (RF02, RNF11).                                                                 |
| ErrorNegocio y sus 4 subclases | exception       | Errores con su código HTTP (sección 3.3).                                                                                                            |

![Figura 2. Diagrama de clases del núcleo: plantilla de caso de uso, eventos, estados, códigos y repositorio base](img/D08/figura-02-diagrama-de-clases-del-nucleo-plantilla-de-caso-de.png)

Figura 2. Diagrama de clases del núcleo: plantilla de caso de uso, eventos, estados, códigos y repositorio base

*Fuente: elaboración propia – F02-clases-nucleo.drawio*

### 5.2. Pedidos y atención (HU02, HU03, HU04)

PedidoViewSet e ItemViewSet exponen las acciones de la sección 6. Cada acción llama a un caso de uso: RegistrarPedido, MarcarLeido, EditarItem, AnularItem, AnularPedido, DecidirAtencionItem, AsignarResponsables, MarcarComprado, RevertirDecision y ReevaluarNoEnviado. DecidirAtencionItem elige la estrategia según la opción que envía el usuario.

| **Estrategia**    | **Estado al que lleva** | **Qué valida**                                                                            | **Fuente**             |
|-------------------|-------------------------|-------------------------------------------------------------------------------------------|------------------------|
| DecisionComprar   | POR_COMPRAR             | Al menos un responsable de compra.                                                        | RF16, RF17, HU04 CA1.1 |
| DecisionStock     | EN_ALMACEN              | Quién separa el ítem del almacén.                                                         | RF16, HU04 CA1.2       |
| DecisionParcial   | Dos líneas ligadas      | La suma de las dos cantidades es igual a la del ítem; cada línea toma su propia decisión. | RF19, RN06, HU04 CA4.3 |
| DecisionReemplazo | Marca, no estado        | Descripción del sustituto; acompaña a Comprar o Stock.                                    | RN07, HU04 CA1.3       |
| DecisionPostergar | POSTERGADO              | Motivo y fecha prevista futura.                                                           | RF21, RN10             |
| DecisionConsultar | EN_CONSULTA             | Pregunta para la unidad minera.                                                           | RF12, HU04 CA1.4       |
| DecisionNoEnviar  | NO_ENVIADO              | Motivo de la lista y comentario.                                                          | RF20, RN08, RN09       |

*CalculadoraEstadoPedido recalcula el estado del pedido después de cada cambio de sus ítems con las reglas del D03 §8.3 (figura 15). ItemRepositorio.dividir() crea las líneas de una división y las liga al ítem original (columna item_origen_id del D07).*

![Figura 3. Diagrama de clases de los módulos pedidos y atención](img/D08/figura-03-diagrama-de-clases-de-los-modulos-pedidos-y-atencio.png)

Figura 3. Diagrama de clases de los módulos pedidos y atención

*Fuente: elaboración propia – F03-clases-pedidos-atencion.drawio*

*Las rutas detalladas que muestra la nota son una propuesta de este documento (sección 11).*

### 5.3. Despachos y recepción (HU05, HU06)

DespachoViewSet atiende el registro del despacho, la guía imprimible, el ajuste de la salida, la recepción y la anulación. RegistrarDespacho, ConfirmarRecepcion y AnularDespacho cambian a la vez los ítems y las órdenes de los equipos incluidos (RF36) y recalculan cada pedido afectado (HU05 CA2.5). DivisorLineas aplica las divisiones por cantidad: al despachar menos de lo que hay (RN23), al recibir menos de lo enviado (RN24) y al pedir una reposición (RN12).

![Figura 4. Diagrama de clases del módulo despachos](img/D08/figura-04-diagrama-de-clases-del-modulo-despachos.png)

Figura 4. Diagrama de clases del módulo despachos

*Fuente: elaboración propia – F04-clases-despachos.drawio*

*El serializador oculta el DNI y el teléfono del conductor al Personal de Unidad Minera (RNF13, HU05 CA1.5).*

### 5.4. Mantenimiento de equipos (HU07)

OrdenViewSet registra la falla, cambia la etapa de la orden, da de baja el equipo y muestra los tiempos por etapa. Los traslados entre la mina y la oficina no se registran aquí: los aplica el módulo de despachos cuando el equipo viaja en un despacho. CalculadoraTiempos lee la vista v_tiempo_etapa_orden del D07 (RF39).

![Figura 5. Diagrama de clases del módulo mantenimiento](img/D08/figura-05-diagrama-de-clases-del-modulo-mantenimiento.png)

Figura 5. Diagrama de clases del módulo mantenimiento

*Fuente: elaboración propia – F05-clases-mantenimiento.drawio*

### 5.5. Notificaciones, auditoría, cuentas y tareas programadas (HU01, HU08, HU09)

SuscriptorNotificaciones recibe cada evento, decide los destinatarios con ResolutorDestinatarios, arma el mensaje con FabricaMensajes y lo envía por los canales: primero la bandeja interna (RF42) y luego Web Push (RF41). SuscriptorAuditoria guarda cada evento en la auditoría de solo inserción (RF44) y ReceptorSesion registra los inicios de sesión correctos y fallidos. Las cuentas usan las tablas usuario y rol de la tesis como modelos no administrados. Las tareas programadas son comandos de Django que ejecuta cron.

![Figura 6. Diagrama de clases de notificaciones, auditoría, cuentas y tareas programadas](img/D08/figura-06-diagrama-de-clases-de-notificaciones-auditoria-cuen.png)

Figura 6. Diagrama de clases de notificaciones, auditoría, cuentas y tareas programadas

*Fuente: elaboración propia – F06-clases-notificaciones-auditoria-cuentas.drawio*

*reactivar_postergados es una propuesta de este documento; los otros tres comandos vienen del D06 §7.3.*

### 5.6. Frontend Angular (PWA)

Los servicios de datos heredan de CrudServiceBase\<T\>. AuthService guarda el perfil del usuario y los guards sesionGuard y perfilGuard protegen las rutas. Tres interceptores agregan la cookie y el token CSRF, traducen los errores HTTP y detectan la falta de conexión. BorradoresService guarda en IndexedDB los pedidos creados sin señal y SincronizacionService los envía con su uuid_cliente cuando vuelve la conexión (RF08, D06 §11).

| **Clase del frontend**                                  | **Responsabilidad**                                                        | **Fuente**          |
|---------------------------------------------------------|----------------------------------------------------------------------------|---------------------|
| CrudServiceBase\<T\>                                    | Listar, obtener, crear y ejecutar acciones POST con nombre sobre /api/v1/. | D06 §8              |
| AuthService, sesionGuard, perfilGuard                   | Sesión, perfil y rutas permitidas por perfil.                              | RF01, RF02          |
| credencialesInterceptor                                 | Envía la cookie de sesión y la cabecera X-CSRFToken.                       | D06 §13             |
| erroresInterceptor                                      | 401 lleva al inicio de sesión; 403 muestra un aviso; 409 recarga y avisa.  | RN22                |
| conexionInterceptor                                     | Sin conexión, avisa y deriva el pedido nuevo a borradores.                 | RF08, RNF06         |
| BorradoresService, SincronizacionService                | Guardan y envían los pedidos creados sin señal sin duplicarlos.            | RF08, D06 §11       |
| NotificacionesPushService, BandejaNotificacionesService | Suscripción Web Push y contador de no leídas consultado cada 60 segundos.  | RF41, RF42, D06 §12 |

![Figura 7. Diagrama de clases del frontend Angular](img/D08/figura-07-diagrama-de-clases-del-frontend-angular.png)

Figura 7. Diagrama de clases del frontend Angular

*Fuente: elaboración propia – F07-clases-frontend.drawio*

## 6. INTERFAZ DE LA API REST

La tabla siguiente detalla las rutas que exponen los ViewSet de las figuras 3 a 6, siguiendo las convenciones del D06 §7.4: rutas en español y en plural bajo /api/v1/, y una acción POST con nombre para cada cambio de estado. Las rutas detalladas son una «Propuesta – pendiente de confirmar por el usuario». Los pedidos, despachos y órdenes se identifican por su código (PED-, DES-, MAN-), que es el que ven los usuarios; los ítems, vehículos, equipos y usuarios, por su id.

| **Método y ruta**                                                                                       | **Caso de uso**                          | **Perfiles**                                | **Origen**             |
|---------------------------------------------------------------------------------------------------------|------------------------------------------|---------------------------------------------|------------------------|
| GET /pedidos/ · GET /pedidos/{codigo}/                                                                  | Consulta (solo lectura)                  | Mina, Oficina, Administrador                | RF13, RF46             |
| POST /pedidos/                                                                                          | RegistrarPedido                          | Mina; Oficina a nombre del solicitante      | RF05–RF09              |
| POST /pedidos/{codigo}/leido/                                                                           | MarcarLeido                              | Oficina                                     | RF15                   |
| POST /pedidos/{codigo}/agregar-items/                                                                   | EditarItem (ítems nuevos)                | Solicitante                                 | RF10                   |
| POST /pedidos/{codigo}/anular/                                                                          | AnularPedido                             | Solicitante, quien registró, Administrador  | RF11, RN11             |
| PATCH /items/{id}/                                                                                      | EditarItem                               | Solicitante, antes de la lectura            | RF10                   |
| POST /items/{id}/decidir/                                                                               | DecidirAtencionItem                      | Oficina                                     | RF16, RF19–RF21        |
| POST /items/{id}/asignar/                                                                               | AsignarResponsables                      | Oficina                                     | RF17, RN05             |
| POST /items/{id}/marcar-comprado/                                                                       | MarcarComprado                           | Oficina                                     | RF18                   |
| POST /items/{id}/revertir/                                                                              | RevertirDecision                         | Oficina                                     | RN25                   |
| POST /items/{id}/reevaluar/                                                                             | ReevaluarNoEnviado                       | Oficina                                     | RF20                   |
| POST /items/{id}/responder/                                                                             | Responder la consulta                    | Mina                                        | RF12                   |
| POST /items/{id}/anular/                                                                                | AnularItem                               | Solicitante, quien registró, Administrador  | RF11, RN11             |
| GET y POST /despachos/ · GET /despachos/{codigo}/                                                       | RegistrarDespacho y consulta             | Oficina; Mina solo hacia la oficina         | RF24, RF25, HU05 CA2.6 |
| GET /despachos/{codigo}/guia/                                                                           | GenerarGuia                              | Oficina, Mina                               | RF26                   |
| POST /despachos/{codigo}/confirmar-salida/                                                              | ConfirmarSalida (ajuste de la salida)    | Quien registró, Oficina                     | HU05 CA2.8             |
| POST /despachos/{codigo}/recepcion/                                                                     | ConfirmarRecepcion, GenerarReposicion    | Sede de destino                             | RF29–RF31              |
| POST /despachos/{codigo}/anular/                                                                        | AnularDespacho                           | Quien registró, Oficina, Administrador      | RF54                   |
| GET y POST /vehiculos/ · GET /vehiculos/{id}/historial/                                                 | RegistrarVehiculoConConductor y consulta | Oficina                                     | RF27, RF28             |
| GET y POST /ordenes/ · GET /ordenes/{codigo}/                                                           | ReportarFalla y consulta                 | Mina reporta; Oficina gestiona              | RF32–RF34              |
| POST /ordenes/{codigo}/cambiar-etapa/                                                                   | CambiarEtapaOrden                        | Oficina; Mina en las etapas marcadas (mina) | RF35, RF37             |
| POST /ordenes/{codigo}/dar-de-baja/                                                                     | DarDeBajaEquipo                          | Oficina                                     | RF38                   |
| GET /ordenes/{codigo}/tiempos/                                                                          | ConsultarTiempos                         | Oficina, Administrador                      | RF39                   |
| GET y POST /equipos/ · GET /equipos/ubicacion/ · GET /equipos/{id}/historial/                           | RegistrarEquipo y consultas              | Oficina, Mina                               | RF32, RF40             |
| GET /notificaciones/ · POST /notificaciones/{id}/leida/                                                 | Bandeja de notificaciones                | Todos                                       | RF42                   |
| POST /suscripciones-push/                                                                               | Registrar la suscripción del navegador   | Todos                                       | RF41                   |
| GET /sesion/csrf/ · POST /sesion/iniciar/ · POST /sesion/cerrar/ · POST /sesion/recuperar-clave/        | Sesión                                   | Todos                                       | RF01, RF04             |
| GET, POST y PATCH /usuarios/ · POST /usuarios/{id}/desactivar/ · POST /usuarios/{id}/restablecer-clave/ | Administración de usuarios               | Administrador                               | RF03                   |

*Los catálogos y parámetros (HU01), la auditoría (RF47) y los reportes (HU10) se exponen como listados y filtros de solo lectura o de mantenimiento simple bajo /catalogos/, /auditoria/ y /reportes/, con la paginación de 20 registros del D06 §7.4. Las rutas de catálogos se definirán con sus pantallas en el Sprint 1.*

## 7. DIAGRAMAS DE SECUENCIA

Las figuras 8 a 13 muestran cómo colaboran las clases en los flujos principales. Se eligieron los flujos que cambian más de un registro a la vez o que tienen reglas de concurrencia, porque son los que más riesgo tienen de quedar a medias.

### 7.1. Registrar un pedido (HU02)

- El usuario de la unidad minera envía el pedido desde NuevoPedidoPage; el frontend genera el uuid_cliente en el dispositivo.
- RegistrarPedido busca primero un pedido con ese uuid_cliente: si ya existe, lo devuelve sin crear otro (respuesta 200). Así un reenvío por falta de señal no duplica el pedido (RF08, RNF06).
- Si no existe, en una sola transacción pide el código PED, guarda el pedido con sus ítems en REGISTRADO, publica el evento y confirma (respuesta 201). La oficina recibe el aviso después de confirmar.

![Figura 8. Secuencia: registrar un pedido sin duplicados](img/D08/figura-08-secuencia-registrar-un-pedido-sin-duplicados.png)

Figura 8. Secuencia: registrar un pedido sin duplicados

*Fuente: elaboración propia – F08-secuencia-registrar-pedido.drawio*

### 7.2. Decidir la atención de un ítem (HU03, HU04)

- El Personal de Oficina abre el pedido, que queda marcado como leído (RF15).
- Al elegir una decisión, el frontend envía la opción con la versión que el usuario vio. El repositorio bloquea el ítem y, si la versión cambió, responde 409 y el frontend recarga (RN22).
- La estrategia de la opción valida sus datos y la máquina de estados del ítem da el nuevo estado (por ejemplo, REGISTRADO → POR_COMPRAR). Luego se recalcula el pedido (LEIDO → EN_ATENCION) y se publica el evento.

![Figura 9. Secuencia: decidir la atención de un ítem con control de versión](img/D08/figura-09-secuencia-decidir-la-atencion-de-un-item-con-contro.png)

Figura 9. Secuencia: decidir la atención de un ítem con control de versión

*Fuente: elaboración propia – F09-secuencia-decidir-item.drawio*

### 7.3. Registrar un despacho (HU05)

- Se valida el sentido según el perfil (CA2.6), las cantidades (CA2.4) y el motivo si no hay carga (CA2.7).
- Por cada ítem, DivisorLineas separa lo enviado de lo que queda EN_ALMACEN (RN23); por cada equipo, la orden pasa al traslado correspondiente (RF36); por cada pedido afectado, se recalcula su estado (CA2.5).
- El despacho recibe el código DES en EN_TRANSITO y la guía se obtiene con una consulta aparte (RF26).

![Figura 10. Secuencia: registrar un despacho con ítems, equipos y pedidos](img/D08/figura-10-secuencia-registrar-un-despacho-con-items-equipos.png)

Figura 10. Secuencia: registrar un despacho con ítems, equipos y pedidos

*Fuente: elaboración propia – F10-secuencia-registrar-despacho.drawio*

### 7.4. Confirmar la recepción (HU06)

- La sede de destino registra la cantidad recibida y el estado de cada línea.
- Si llegó menos de lo enviado, la línea se divide: lo recibido toma su estado y la diferencia pasa a FALTANTE (RN24, ejemplo de 7 de 10). Un equipo recibido en la unidad minera cierra su orden en EN_OPERACION.
- Cuando la última línea tiene recepción, el despacho pasa a RECIBIDO; luego se recalculan los pedidos y se publica el evento.

![Figura 11. Secuencia: confirmar la recepción con faltantes](img/D08/figura-11-secuencia-confirmar-la-recepcion-con-faltantes.png)

Figura 11. Secuencia: confirmar la recepción con faltantes

*Fuente: elaboración propia – F11-secuencia-confirmar-recepcion.drawio*

### 7.5. Reportar una falla y cambiar la etapa de la orden (HU07)

- ReportarFalla rechaza la falla de un equipo que ya tiene una orden abierta o que está dado de baja (RN26); si no, crea la orden MAN en REPORTADO. La base de datos respalda la regla con un índice único parcial (D07).
- CambiarEtapaOrden pide a la máquina de la orden el siguiente estado; si el evento no vale en el estado actual responde 409. Para EN_TALLER exige el taller (RF37) y en cada etapa valida el responsable (RF35).

![Figura 12. Secuencia: reportar una falla y cambiar la etapa de la orden](img/D08/figura-12-secuencia-reportar-una-falla-y-cambiar-la-etapa-de.png)

Figura 12. Secuencia: reportar una falla y cambiar la etapa de la orden

*Fuente: elaboración propia – F12-secuencia-orden-mantenimiento.drawio*

### 7.6. Tareas programadas (HU08)

- alertas_por_plazo busca los pedidos que siguen sin leer después del plazo de alerta de su tipo y avisa a la oficina (RF43, HU08 CA3.1–CA3.5).
- reactivar_postergados devuelve a REGISTRADO los ítems postergados cuya fecha prevista llegó (RN10, HU04 CA6.3). Es una «Propuesta – pendiente de confirmar por el usuario»: el D06 no lo listaba y se propone ejecutarlo una vez al día, a las 00:05 de Lima.
- reintentar_push reenvía cada 5 minutos, hasta 3 intentos, las notificaciones push que fallaron; si el servicio responde 404 o 410, desactiva la suscripción.
- respaldar_bd hace el respaldo diario de la base de datos descrito en el D06.

![Figura 13. Secuencia: tareas programadas con cron](img/D08/figura-13-secuencia-tareas-programadas-con-cron.png)

Figura 13. Secuencia: tareas programadas con cron

*Fuente: elaboración propia – F13-secuencia-tareas-programadas.drawio*

## 8. DIAGRAMAS DE ESTADOS

Las figuras 14 a 17 dibujan los estados del D03 sección 8. Cada transición se implementa en la máquina de estados de su entidad (figura 2), de modo que el código y el diagrama dicen lo mismo. Los nombres de eventos que usa el código (por ejemplo, comprar, despachar, recibir, faltar) son una propuesta de este documento.

### 8.1. Ítem del pedido

Los estados del ítem se agrupan en dos estados compuestos: «Pendiente de despacho», del que se puede anular el ítem (RN11), y dentro de él «Con decisión de atención», del que se puede revertir la decisión (RN25).

| **Estado de origen**                | **Evento**                                         | **Estado de destino**                              | **Quién**                                  | **Fuente**       |
|-------------------------------------|----------------------------------------------------|----------------------------------------------------|--------------------------------------------|------------------|
| (inicio)                            | Registro del pedido                                | REGISTRADO                                         | Mina u Oficina                             | RF05, RF09       |
| REGISTRADO                          | Consultar                                          | EN_CONSULTA                                        | Oficina                                    | RF12             |
| EN_CONSULTA                         | La unidad minera responde                          | REGISTRADO                                         | Mina                                       | RF12             |
| REGISTRADO                          | Comprar · Stock · Postergar · No enviar            | POR_COMPRAR · EN_ALMACEN · POSTERGADO · NO_ENVIADO | Oficina                                    | RF16, RF20, RF21 |
| REGISTRADO                          | Parcial                                            | Dos líneas ligadas, cada una con su decisión       | Oficina                                    | RF19, RN06       |
| POSTERGADO                          | Llega la fecha prevista                            | REGISTRADO                                         | Sistema                                    | RN10             |
| POR_COMPRAR                         | Marcar como comprado                               | EN_ALMACEN                                         | Oficina                                    | RF18             |
| POR_COMPRAR                         | No se consiguió hoy · No se consigue               | POSTERGADO · NO_ENVIADO                            | Oficina                                    | D03 §8.1         |
| POR_COMPRAR, EN_ALMACEN, POSTERGADO | Revertir la decisión                               | REGISTRADO                                         | Oficina                                    | RN25             |
| NO_ENVIADO                          | Reevaluar, con comentario                          | REGISTRADO                                         | Oficina                                    | RF20, RN08       |
| EN_ALMACEN                          | Incluir en un despacho                             | DESPACHADO                                         | Oficina                                    | RF24, RN23       |
| DESPACHADO                          | Anulación del despacho                             | EN_ALMACEN                                         | Oficina, Administrador                     | RF54             |
| DESPACHADO                          | Recepción conforme · dañada o diferente · no llegó | RECIBIDO · RECIBIDO_CON_OBSERVACION · FALTANTE     | Mina                                       | RF29, RN24       |
| FALTANTE                            | Se decide de nuevo                                 | REGISTRADO                                         | Oficina                                    | RF30             |
| Pendiente de despacho, FALTANTE     | Anular el ítem                                     | ANULADO                                            | Solicitante, quien registró, Administrador | RF11, RN11       |

*Estados finales: RECIBIDO, RECIBIDO_CON_OBSERVACION, NO_ENVIADO y ANULADO. NO_ENVIADO es final, pero admite la reevaluación. La reposición (RF31, RN12) no cambia el ítem original: crea un ítem nuevo en REGISTRADO ligado a él.*

![Figura 14. Diagrama de estados del ítem del pedido](img/D08/figura-14-diagrama-de-estados-del-item-del-pedido.png)

Figura 14. Diagrama de estados del ítem del pedido

*Fuente: elaboración propia – F14-estados-item.drawio*

### 8.2. Pedido

El estado del pedido no tiene eventos propios, salvo la anulación: se calcula a partir de sus ítems cada vez que cambian. La figura 15 lo muestra como una cadena de puntos de elección que se evalúan en orden; el primero que se cumple da el estado.

| **Orden** | **Estado**              | **Condición (D03 §8.3)**                                             |
|-----------|-------------------------|----------------------------------------------------------------------|
| 1         | ANULADO                 | El pedido fue anulado o todos sus ítems están ANULADO.               |
| 2         | CERRADO                 | Todos los ítems no anulados están en un estado final.                |
| 3         | RECIBIDO_CON_PENDIENTES | Hay al menos una recepción y quedan ítems sin estado final.          |
| 4         | DESPACHADO              | Sin recepciones; todos los ítems sin estado final están DESPACHADO.  |
| 5         | DESPACHO_PARCIAL        | Sin recepciones; algún ítem DESPACHADO y otros siguen en la oficina. |
| 6         | EN_ATENCION             | Algún ítem tiene una decisión y ninguno se ha despachado.            |
| 7         | LEIDO                   | La oficina lo leyó y todos los ítems están REGISTRADO.               |
| 8         | ENVIADO                 | En cualquier otro caso: nadie de la oficina lo ha leído.             |

![Figura 15. Diagrama de estados del pedido: estado calculado a partir de sus ítems](img/D08/figura-15-diagrama-de-estados-del-pedido-estado-calculado-a.png)

Figura 15. Diagrama de estados del pedido: estado calculado a partir de sus ítems

*Fuente: elaboración propia – F15-estados-pedido.drawio*

### 8.3. Orden de mantenimiento

| **Estado de origen**                      | **Evento**                                          | **Estado de destino**                  | **Quién**              | **Fuente**       |
|-------------------------------------------|-----------------------------------------------------|----------------------------------------|------------------------|------------------|
| (inicio)                                  | Reporte de la falla                                 | REPORTADO                              | Mina                   | RF32, RF33       |
| REPORTADO                                 | Falla resuelta en la unidad minera, con comentario  | EN_OPERACION                           | Mina                   | D03 §8.2         |
| REPORTADO                                 | Despacho hacia la oficina                           | EN_TRASLADO_A_OFICINA                  | Oficina o Mina         | RF36             |
| EN_TRASLADO_A_OFICINA                     | Recepción del equipo                                | EN_OFICINA                             | Oficina                | RF36             |
| EN_OFICINA                                | Entrega al taller · No requiere taller · Baja       | EN_TALLER · EN_ALMACEN · DADO_DE_BAJA  | Oficina                | RF35, RF37, RF38 |
| EN_TALLER                                 | Recojo del equipo reparado · Sin reparación posible | EN_ALMACEN · DADO_DE_BAJA              | Oficina                | RF35, RF38       |
| EN_ALMACEN                                | Despacho hacia la unidad minera                     | EN_TRASLADO_A_MINA                     | Oficina                | RF36             |
| EN_TRASLADO_A_MINA                        | Recepción del equipo                                | EN_OPERACION                           | Mina                   | RF36             |
| EN_TRASLADO_A_OFICINA, EN_TRASLADO_A_MINA | Anulación del despacho                              | Estado previo (REPORTADO o EN_ALMACEN) | Oficina, Administrador | RF54             |

*Estados finales: EN_OPERACION (orden cerrada) y DADO_DE_BAJA (equipo inactivo). Un equipo tiene como máximo una orden abierta y uno dado de baja no admite órdenes nuevas (RN26).*

![Figura 16. Diagrama de estados de la orden de mantenimiento](img/D08/figura-16-diagrama-de-estados-de-la-orden-de-mantenimiento.png)

Figura 16. Diagrama de estados de la orden de mantenimiento

*Fuente: elaboración propia – F16-estados-orden.drawio*

### 8.4. Despacho

El despacho no estaba en la lista inicial de este documento, pero se incluye porque su anulación y su recepción cambian los estados del ítem y de la orden.

| **Estado de origen** | **Evento**                           | **Estado de destino** | **Condición**                  | **Fuente**             |
|----------------------|--------------------------------------|-----------------------|--------------------------------|------------------------|
| (inicio)             | Registrar el despacho                | EN_TRANSITO           | —                              | RF24, RF25             |
| EN_TRANSITO          | Ajustar la fecha y hora de salida    | EN_TRANSITO           | Sin recepciones                | HU05 CA2.8             |
| EN_TRANSITO          | Recepción de una parte de las líneas | EN_TRANSITO           | Quedan líneas por recibir      | Deducido del D03 §8.4  |
| EN_TRANSITO          | Recepción de la última línea         | RECIBIDO              | Todas las líneas con recepción | RF29                   |
| EN_TRANSITO          | Anular con motivo                    | ANULADO               | Sin recepciones                | RF54, HU05 CA5.1–CA5.2 |

![Figura 17. Diagrama de estados del despacho](img/D08/figura-17-diagrama-de-estados-del-despacho.png)

Figura 17. Diagrama de estados del despacho

*Fuente: elaboración propia – F17-estados-despacho.drawio*

## 9. VERIFICACIÓN DEL DISEÑO

Antes de cerrar el documento se revisó el diseño contra las fuentes. La tabla resume lo que se comprobó.

| **N.º** | **Comprobación**                                                                                                                         | **Resultado**                                                                                                                   |
|---------|------------------------------------------------------------------------------------------------------------------------------------------|---------------------------------------------------------------------------------------------------------------------------------|
| 1       | Cada transición del D03 §8.1 (ítem), §8.2 (orden) y §8.4 (despacho) aparece en las figuras 14, 16 y 17 con su evento.                    | Conforme. La permanencia del despacho en EN_TRANSITO tras una recepción parcial se deduce del §8.4 y se indica en la figura 17. |
| 2       | Las 8 reglas del estado del pedido (D03 §8.3) aparecen en el mismo orden en la figura 15 y en la función calcular_estado_pedido del D07. | Conforme. El D07 probó la función con el ejemplo del D03 (prueba P15).                                                          |
| 3       | Cada historia HU01 a HU09 tiene al menos un diagrama de clases y cada flujo con varias escrituras tiene un diagrama de secuencia.        | Conforme. HU10 solo lee vistas y se cubre con el paquete reportes (sección 2.2).                                                |
| 4       | Los patrones del D06 §7.2 tienen una clase concreta.                                                                                     | Conforme (sección 3.2).                                                                                                         |
| 5       | Los nombres de los modelos y atributos coinciden con las tablas y columnas del D07.                                                      | Conforme. Los modelos muestran solo las columnas necesarias para el diseño.                                                     |
| 6       | Los tres comandos de cron del D06 §7.3 aparecen en las figuras 6 y 13.                                                                   | Conforme. Se agregó reactivar_postergados como propuesta – pendiente de confirmar por el usuario.                               |
| 7       | Las acciones que cambian estado son POST con nombre (D06 §7.4).                                                                          | Conforme (sección 6).                                                                                                           |
| 8       | Los perfiles que puede usar cada acción coinciden con el D03 §3.3, RF11, RN11 y RF54.                                                    | Conforme (sección 6).                                                                                                           |

*Las pruebas automáticas de cada caso de uso se escribirán junto con el código durante los sprints, según el plan de pruebas del proyecto. Este documento indica en cada diagrama la regla y el criterio de aceptación que esas pruebas deben cubrir.*

## 10. TRAZABILIDAD CON REQUERIMIENTOS E HISTORIAS DE USUARIO

| **Historia**                                               | **Requerimientos**   | **Clases principales**                                                                                                           | **Figuras**  |
|------------------------------------------------------------|----------------------|----------------------------------------------------------------------------------------------------------------------------------|--------------|
| HU01 Acceder al sistema y administrar usuarios y catálogos | RF01–RF04, RF48–RF50 | SesionViewSet, UsuarioViewSet, UsuarioTesis, UsuarioPerfil, PermisoPorPerfil, AuthService, guards                                | 1, 2, 6, 7   |
| HU02 Registrar y gestionar los pedidos                     | RF05–RF13            | PedidoViewSet, RegistrarPedido, EditarItem, AnularItem, AnularPedido, GeneradorCodigo, BorradoresService, SincronizacionService  | 3, 7, 8, 14  |
| HU03 Recibir y leer los pedidos                            | RF14, RF15           | MarcarLeido, PedidoRepositorio.bandeja_oficina, CalculadoraEstadoPedido                                                          | 3, 9, 15     |
| HU04 Decidir y gestionar la atención de cada ítem          | RF16–RF23            | DecidirAtencionItem, 7 estrategias, AsignarResponsables, MarcarComprado, RevertirDecision, ReevaluarNoEnviado, MaquinaEstadoItem | 3, 9, 14, 15 |
| HU05 Despachar con vehículo, conductor y guía              | RF24–RF28, RF54      | DespachoViewSet, RegistrarDespacho, GenerarGuia, ConfirmarSalida, AnularDespacho, DivisorLineas, MaquinaEstadoDespacho           | 4, 10, 17    |
| HU06 Confirmar la recepción y resolver faltantes           | RF29–RF31            | ConfirmarRecepcion, GenerarReposicion, DivisorLineas                                                                             | 4, 11, 14    |
| HU07 Seguir los equipos en mantenimiento                   | RF32–RF40            | OrdenViewSet, ReportarFalla, CambiarEtapaOrden, DarDeBajaEquipo, MaquinaEstadoOrden, Responsable, CalculadoraTiempos             | 5, 12, 16    |
| HU08 Recibir notificaciones y alertas                      | RF41–RF43            | SuscriptorNotificaciones, FabricaMensajes, CanalBandeja, CanalWebPush, comandos de cron, NotificacionesPushService               | 6, 7, 13     |
| HU09 Consultar el historial y la auditoría                 | RF44–RF47            | SuscriptorAuditoria, ReceptorSesion, AuditoriaRepositorio, EventoAuditoria                                                       | 2, 6         |
| HU10 Obtener reportes e indicadores                        | RF51–RF53            | Paquete apps.reportes sobre las vistas del D07                                                                                   | 1            |

### 10.1. Reglas de negocio en el diseño

| **Regla**                                                              | **Dónde se aplica**                                                 |
|------------------------------------------------------------------------|---------------------------------------------------------------------|
| RN06 División parcial · RN23 despacho parcial · RN24 recepción parcial | DecisionParcial, DivisorLineas, ItemRepositorio.dividir             |
| RN07 Reemplazo · RN08 y RN09 No enviar                                 | DecisionReemplazo, DecisionNoEnviar, ReevaluarNoEnviado             |
| RN10 Postergación                                                      | DecisionPostergar, comando reactivar_postergados (propuesta)        |
| RN11 Anulación                                                         | AnularItem, AnularPedido y estado compuesto «Pendiente de despacho» |
| RN12 Reposición                                                        | GenerarReposicion, DivisorLineas.reposicion                         |
| RN18 Códigos                                                           | GeneradorCodigo con siguiente_correlativo del D07                   |
| RN19 Baja lógica                                                       | Sin acción DELETE en la API; desactivar y anular                    |
| RN22 Concurrencia                                                      | RepositorioBase.bloquear, ConflictoVersion, erroresInterceptor      |
| RN25 Reversión                                                         | RevertirDecision y estado compuesto «Con decisión de atención»      |
| RN26 Una orden abierta por equipo                                      | ReportarFalla, OrdenRepositorio.abierta_de e índice único del D07   |

## 11. DECISIONES PENDIENTES DE CONFIRMAR

Los siguientes puntos no constan en los documentos anteriores. El diseño ya los contempla y ninguno cambia la estructura de capas ni las tablas del D07.

| **N.º** | **Punto**                                        | **Propuesta**                                                                                                 | **Alternativa**                                                                                  | **Efecto si cambia**                                             |
|---------|--------------------------------------------------|---------------------------------------------------------------------------------------------------------------|--------------------------------------------------------------------------------------------------|------------------------------------------------------------------|
| 1       | Rutas detalladas de la API                       | Las de la sección 6, con el código como identificador de pedidos, despachos y órdenes                         | Usar el id numérico en todas las rutas, como el ejemplo del D06 §7.4                             | Cambiar las rutas y los servicios Angular; las clases no cambian |
| 2       | Reactivación de ítems postergados (RN10)         | Comando reactivar_postergados una vez al día, a las 00:05 de Lima                                             | Mostrar el ítem en la bandeja al consultarla, sin cambiar su estado hasta que alguien lo atienda | Quitar un comando y filtrar por fecha en la bandeja              |
| 3       | Ruta para registrar la suscripción push          | POST /api/v1/suscripciones-push/                                                                              | Incluirla dentro de /notificaciones/                                                             | Solo el nombre de la ruta                                        |
| 4       | Nombres de los eventos de las máquinas de estado | comprar, stock, postergar, no_enviar, despachar, recibir, faltar, etc.                                        | Otros nombres                                                                                    | Solo nombres internos del código                                 |
| 5       | Hora del ajuste de salida (CA2.8)                | Acción confirmar-salida que solo cambia la fecha y hora mientras no haya recepciones                          | Permitir el cambio desde la edición del despacho                                                 | Una acción menos                                                 |
| 6       | Puntos abiertos del D06 y del D07                | Se mantienen como están en esos documentos (servidor, dominio, correo, usuarios de la tesis, datos iniciales) | —                                                                                                | No afectan las clases de este documento                          |

## 12. CONCLUSIONES

- El diseño detallado baja la arquitectura del D06 a clases concretas: un núcleo con las clases base de los patrones del D06 y nueve módulos que repiten las mismas cuatro capas, más el frontend Angular con su trabajo sin conexión.
- Los 17 diagramas UML cubren las historias HU01 a HU10 y los estados del D03 sección 8; cada figura indica los requerimientos, reglas y criterios de aceptación que atiende.
- Las reglas más delicadas tienen un lugar único en el código: las transiciones en las máquinas de estado, las decisiones en sus estrategias, las divisiones de líneas en DivisorLineas y la concurrencia en el repositorio base.
- Los diagramas de secuencia muestran que cada operación que cambia varios registros corre en una sola transacción y que el aviso push se envía solo después de confirmarla.
- Quedan 5 propuestas propias de este documento por confirmar; ninguna cambia la estructura del diseño ni de la base de datos. Con este documento se completa la fase de diseño y el Sprint 0 puede empezar a construir el esqueleto del proyecto.

## 13. APROBACIÓN

En señal de conformidad con el diseño detallado descrito y con el compromiso de confirmar los puntos pendientes antes del Sprint 1, firman:

- Firma: **Rubén Omonte Veramendi**, Gerente General – CONSMIN E.I.R.L.
- Firma: **Adler Clin Omonte Sánchez**, Responsable del proyecto

Huánuco, 16 de diciembre de 2026.
