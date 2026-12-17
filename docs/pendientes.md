# Puntos pendientes de confirmar

Nada de esta lista se da por decidido en el código. Cuando el usuario confirme un punto, se actualiza primero el documento del expediente y esta lista, y después el código.

## Preguntas abiertas de esta base

| N.º | Punto | Qué se hizo mientras tanto |
|---|---|---|
| B6 | Flujo paso a paso de los casos de uso. El expediente no lo tiene; cada caso de uso usa los criterios de aceptación como escenarios, y cada uno tiene su diagrama de secuencia. | Pendiente por decisión del usuario (16/12/2026): se escribirá más adelante, solo con información verídica del expediente. |
| B8 | `vehiculo` tiene una llave foránea a `tipo_vehiculo` (D07). `vehiculo` y `chofer` son de HU05 (app `despachos`) y `tipo_vehiculo` es un catálogo base de HU01 (app `catalogos`), pero el D08 §4.1 no permite que `despachos` importe `catalogos`. | Se decide en la F0 de M04: mover `vehiculo` y `chofer` a `catalogos`, o agregar `catalogos` a las dependencias de `despachos` con un ADR. |

## Decisiones de esta base ya resueltas

**17/12/2026.** Desarrollo módulo por módulo, con backend y frontend a la par, en fases F0 a F6 con puerta ([plan-de-desarrollo-por-modulo.md](plan-de-trabajo/plan-de-desarrollo-por-modulo.md)). Las nueve apps del backend y las seis features del frontend se crearon de una vez, vacías. El agente entrega los comandos git para copiar y el autor los ejecuta.

Confirmadas por el usuario el 16/12/2026. Criterio general: usar las mismas versiones y herramientas que la tesis LogisticaMinera, porque ambos sistemas se unirán más adelante.

| N.º | Punto | Decisión | Dónde quedó |
|---|---|---|---|
| B1 | Versiones de Python, Node.js y Angular | Las de la tesis: Python 3.12, Node.js 20, Angular 17.3. Django se mantiene en 5.2 LTS (ADR-02); la tesis usa 5.0 y se alinea al unir los sistemas | [tecnologias.md](arquitectura/estructura/tecnologias.md) |
| B2 | Biblioteca de componentes de interfaz | Angular Material 17.3 y Angular CDK, como la tesis, con un tema propio según el D05 §6 y §10. Componentes y pantallas documentados como base, no como techo | [interfaces-frontend.md](arquitectura/diseno/interfaces-frontend.md) |
| B3 | Pruebas y estilo | Backend: pytest-django, pytest-cov, factory-boy y ruff. Frontend: Karma y Jasmine, ESLint (angular-eslint) y Prettier, como la tesis. El frontend se prueba con el mismo rigor que el backend | [tecnologias.md](arquitectura/estructura/tecnologias.md), skill `pruebas-desde-criterios` |
| B4 | Exportar a Excel (RF53) | openpyxl 3.1, la de la tesis | [tecnologias.md](arquitectura/estructura/tecnologias.md) |
| B5 | Contenido de `postman/` | Colección por historia con entorno local, archivos de prueba y pruebas de carga masiva con datos de iteración, ejecutable con Newman | [postman/README.md](../postman/README.md) |
| B7 | Bibliotecas de apoyo y entornos | Se aplican: django-environ, django-filter, Pillow, idb (IndexedDB). Settings y requirements por entorno: desarrollo, preproducción, producción y pruebas | [guía del entorno](arquitectura/infraestructura/guia-entorno-desarrollo.md) |

## Deuda técnica registrada

| N.º | Deuda | Por qué existe | Cuándo se paga |
|---|---|---|---|
| DT-01 | Angular 17 y Node.js 20 ya no tienen soporte oficial. | Se eligieron para coincidir con la tesis (B1). | Actualizar ambos proyectos juntos (Angular, Material, angular-eslint, TypeScript y Node) antes o durante la unión de los sistemas, con sus pruebas en verde. |
| DT-02 | La tesis usa Django 5.0 (sin soporte) y este sistema Django 5.2 LTS. | ADR-02 fija 5.2. | La tesis sube a 5.2 al unir los sistemas. |

## D03 §13 · Aspectos pendientes de definir

| **N.º** | **Aspecto**                                                          | **Tratamiento previsto**                                                                                                                                                                                                                                                                              |
|---------|----------------------------------------------------------------------|-------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| 1       | Registro del monto de lo comprado (RF22)                             | Requerimiento deseable; se decidirá con la Gerencia General antes del diseño de la base de datos                                                                                                                                                                                                      |
| 2       | Registro del costo de la reparación de un equipo                     | Se mantiene fuera de la versión 1.0, pues el taller no entrega información                                                                                                                                                                                                                            |
| 3       | Plazos de las alertas por pedidos no leídos o con ítems sin decisión | Se proponen 30 minutos para los pedidos urgentes y tres horas para los regulares, configurables por el Administrador (RF50)                                                                                                                                                                           |
| 4       | Nombre legal de la empresa para los documentos                       | Se usará la razón social que figura en el RUC, confirmada por la Gerencia General                                                                                                                                                                                                                     |
| 5       | Proveedor y plan del servidor en la nube                             | Se definirá en la arquitectura (D06). Los planes gratuitos evaluados suspenden el servicio por inactividad, no incluyen respaldos ni tareas programadas o eliminan la base de datos al vencer, por lo que no cumplen RNF07 ni RNF08 ni permiten las alertas (RF43); se requiere un plan de bajo costo |

## D06 §17 · Decisiones de arquitectura (7)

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

## D07 §15 · Decisiones de base de datos (7)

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

## D08 §11 · Decisiones de diseño (5 propias más el punto 6)

Los siguientes puntos no constan en los documentos anteriores. El diseño ya los contempla y ninguno cambia la estructura de capas ni las tablas del D07.

| **N.º** | **Punto**                                        | **Propuesta**                                                                                                 | **Alternativa**                                                                                  | **Efecto si cambia**                                             |
|---------|--------------------------------------------------|---------------------------------------------------------------------------------------------------------------|--------------------------------------------------------------------------------------------------|------------------------------------------------------------------|
| 1       | Rutas detalladas de la API                       | Las de la sección 6, con el código como identificador de pedidos, despachos y órdenes                         | Usar el id numérico en todas las rutas, como el ejemplo del D06 §7.4                             | Cambiar las rutas y los servicios Angular; las clases no cambian |
| 2       | Reactivación de ítems postergados (RN10)         | Comando reactivar_postergados una vez al día, a las 00:05 de Lima                                             | Mostrar el ítem en la bandeja al consultarla, sin cambiar su estado hasta que alguien lo atienda | Quitar un comando y filtrar por fecha en la bandeja              |
| 3       | Ruta para registrar la suscripción push          | POST /api/v1/suscripciones-push/                                                                              | Incluirla dentro de /notificaciones/                                                             | Solo el nombre de la ruta                                        |
| 4       | Nombres de los eventos de las máquinas de estado | comprar, stock, postergar, no_enviar, despachar, recibir, faltar, etc.                                        | Otros nombres                                                                                    | Solo nombres internos del código                                 |
| 5       | Hora del ajuste de salida (CA2.8)                | Acción confirmar-salida que solo cambia la fecha y hora mientras no haya recepciones                          | Permitir el cambio desde la edición del despacho                                                 | Una acción menos                                                 |
| 6       | Puntos abiertos del D06 y del D07                | Se mantienen como están en esos documentos (servidor, dominio, correo, usuarios de la tesis, datos iniciales) | —                                                                                                | No afectan las clases de este documento                          |

