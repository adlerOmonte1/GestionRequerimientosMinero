# Criterios de diseño, paquetes y clases

> Copia fiel de [D08 3. CRITERIOS](../../expediente/D08-diseno-detallado-uml.md).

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

![Figura 1. Diagrama de paquetes del frontend y del backend](../../expediente/img/D08/figura-01-diagrama-de-paquetes-del-frontend-y-del-backend.png)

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

> Orientativo. Estas figuras son la propuesta del D08 para el código y pueden cambiar al programar. Lo que se valida es el modelo de datos ([entidad-relación](../../diagramas/entidad-relacion.md)), los [estados](../../diagramas/estados.md) y los diagramas de secuencia de cada caso de uso.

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

![Figura 2. Diagrama de clases del núcleo: plantilla de caso de uso, eventos, estados, códigos y repositorio base](../../expediente/img/D08/figura-02-diagrama-de-clases-del-nucleo-plantilla-de-caso-de.png)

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

![Figura 3. Diagrama de clases de los módulos pedidos y atención](../../expediente/img/D08/figura-03-diagrama-de-clases-de-los-modulos-pedidos-y-atencio.png)

Figura 3. Diagrama de clases de los módulos pedidos y atención

*Fuente: elaboración propia – F03-clases-pedidos-atencion.drawio*

*Las rutas detalladas que muestra la nota son una propuesta de este documento (sección 11).*

### 5.3. Despachos y recepción (HU05, HU06)

DespachoViewSet atiende el registro del despacho, la guía imprimible, el ajuste de la salida, la recepción y la anulación. RegistrarDespacho, ConfirmarRecepcion y AnularDespacho cambian a la vez los ítems y las órdenes de los equipos incluidos (RF36) y recalculan cada pedido afectado (HU05 CA2.5). DivisorLineas aplica las divisiones por cantidad: al despachar menos de lo que hay (RN23), al recibir menos de lo enviado (RN24) y al pedir una reposición (RN12).

![Figura 4. Diagrama de clases del módulo despachos](../../expediente/img/D08/figura-04-diagrama-de-clases-del-modulo-despachos.png)

Figura 4. Diagrama de clases del módulo despachos

*Fuente: elaboración propia – F04-clases-despachos.drawio*

*El serializador oculta el DNI y el teléfono del conductor al Personal de Unidad Minera (RNF13, HU05 CA1.5).*

### 5.4. Mantenimiento de equipos (HU07)

OrdenViewSet registra la falla, cambia la etapa de la orden, da de baja el equipo y muestra los tiempos por etapa. Los traslados entre la mina y la oficina no se registran aquí: los aplica el módulo de despachos cuando el equipo viaja en un despacho. CalculadoraTiempos lee la vista v_tiempo_etapa_orden del D07 (RF39).

![Figura 5. Diagrama de clases del módulo mantenimiento](../../expediente/img/D08/figura-05-diagrama-de-clases-del-modulo-mantenimiento.png)

Figura 5. Diagrama de clases del módulo mantenimiento

*Fuente: elaboración propia – F05-clases-mantenimiento.drawio*

### 5.5. Notificaciones, auditoría, cuentas y tareas programadas (HU01, HU08, HU09)

SuscriptorNotificaciones recibe cada evento, decide los destinatarios con ResolutorDestinatarios, arma el mensaje con FabricaMensajes y lo envía por los canales: primero la bandeja interna (RF42) y luego Web Push (RF41). SuscriptorAuditoria guarda cada evento en la auditoría de solo inserción (RF44) y ReceptorSesion registra los inicios de sesión correctos y fallidos. Las cuentas usan las tablas propias `usuario` y `rol` del esquema «pedidos» (corregido el 17/12/2026 por el ADR-18; la versión del D08 leía las tablas de otro sistema). Las tareas programadas son comandos de Django que ejecuta cron.

![Figura 6. Diagrama de clases de notificaciones, auditoría, cuentas y tareas programadas](../../expediente/img/D08/figura-06-diagrama-de-clases-de-notificaciones-auditoria-cuen.png)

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

![Figura 7. Diagrama de clases del frontend Angular](../../expediente/img/D08/figura-07-diagrama-de-clases-del-frontend-angular.png)

Figura 7. Diagrama de clases del frontend Angular

*Fuente: elaboración propia – F07-clases-frontend.drawio*
