# Requerimientos no funcionales (D03 §6)

| RNF | Categoría | Texto | Verificación |
|---|---|---|---|
| RNF01 | Usabilidad | El registro de un pedido de cinco ítems deberá poder completarse en menos de tres minutos por un usuario con capacitación básica. | Se medirá con usuarios de la unidad minera sobre los prototipos (D05) y sobre el sistema. |
| RNF02 | Usabilidad | La interfaz deberá ser sencilla y estar en español, con un máximo de tres datos obligatorios por ítem y controles táctiles de al menos 44 × 44 píxeles, para su uso cómodo desde un teléfono móvil. | Heurísticas de usabilidad de Nielsen; guías de interfaz de Apple y Google. |
| RNF03 | Usabilidad | Las pantallas principales de cada perfil deberán validarse con prototipos antes de su construcción. | Revisión con el patrocinador y los usuarios clave. |
| RNF04 | Rendimiento y eficiencia | El 95 % de las consultas de listados (páginas de hasta 20 registros) deberá responder en menos de tres segundos con la conexión satelital de la unidad minera. | Objetivo de diseño; se mide con pruebas de rendimiento. |
| RNF05 | Rendimiento y eficiencia | La aplicación deberá minimizar el volumen de datos transferido: paginación de listados, imágenes comprimidas en el dispositivo antes de su envío (hasta 1 MB por imagen) y respuestas de la API acotadas. | Conexión satelital compartida. |
| RNF06 | Fiabilidad y disponibilidad | Ningún pedido registrado, incluso sin conexión, deberá perderse ni duplicarse; cada pedido llevará un identificador único generado en el dispositivo. | Problema P6. |
| RNF07 | Fiabilidad y disponibilidad | El sistema deberá disponer de copias de respaldo diarias de la base de datos, con prueba periódica de restauración. | Riesgo de pérdida de datos (D01). |
| RNF08 | Fiabilidad y disponibilidad | El sistema deberá estar disponible las 24 horas, todos los días, con una disponibilidad mensual no menor de 99 %, incluidos los horarios de madrugada en que se atienden pedidos urgentes; el servicio no deberá suspenderse por inactividad. | Decisión de no establecer hora de corte. |
| RNF09 | Seguridad | Toda comunicación entre la aplicación y el servidor deberá realizarse mediante HTTPS. | Buenas prácticas. |
| RNF10 | Seguridad | Las contraseñas deberán almacenarse cifradas con un algoritmo de resumen seguro, nunca en texto plano. | Buenas prácticas. |
| RNF11 | Seguridad | El acceso a cada función deberá controlarse por perfil en el servidor, no solo en la interfaz. | Control de acceso. |
| RNF12 | Seguridad | La auditoría deberá ser de solo inserción: ningún usuario, incluido el Administrador, podrá modificarla ni eliminarla. | Problema P7. |
| RNF13 | Seguridad | Los datos personales de los conductores deberán tratarse conforme a la Ley N.º 29733, Ley de Protección de Datos Personales, y ser accesibles solo al personal autorizado. | Normativa vigente. |
| RNF22 | Seguridad | La sesión deberá vencer tras un periodo de inactividad configurable, y la cuenta deberá bloquearse temporalmente tras cinco intentos fallidos consecutivos de inicio de sesión. | Buenas prácticas (OWASP). |
| RNF14 | Compatibilidad y portabilidad | La aplicación deberá funcionar en Chrome para Android, Safari para iPhone y en navegadores de escritorio, con diseño adaptable al tamaño de pantalla. | Dispositivos de los usuarios. |
| RNF15 | Compatibilidad y portabilidad | En iPhone, las notificaciones push requerirán que la aplicación se agregue a la pantalla de inicio; el sistema deberá guiar al usuario en ese paso. | Limitación de la plataforma. |
| RNF16 | Compatibilidad y portabilidad | El sistema deberá poder ejecutarse en un entorno local durante el desarrollo y desplegarse en un servidor en la nube al completarse la construcción, sin cambios en el código. | Restricción del proyecto (D01). |
| RNF17 | Interoperabilidad | La base de datos deberá ser independiente y seguir las convenciones del sistema de ingresos de mineral de la empresa (nombres en español, códigos con reinicio anual, baja lógica y auditoría por operación), de modo que ambos sistemas puedan integrarse en el futuro sin modificar las tablas existentes de aquel. | Decisión de diseño. |
| RNF18 | Interoperabilidad | El sistema no deberá gestionar pesaje, tara ni ingresos de mineral. | Alcance (D01). |
| RNF19 | Mantenibilidad | El código deberá organizarse en capas (modelos, repositorios, servicios, serializadores y vistas), aplicar principios SOLID y patrones de diseño, y estar cubierto por pruebas automáticas en las reglas de negocio principales. | Pautas técnicas del proyecto. |
| RNF20 | Mantenibilidad | Todo cambio deberá registrarse en el control de versiones Git con mensajes convencionales, y todo error deberá registrarse como incidente con su resolución. | Entregables D10 y D11. |
| RNF21 | Mantenibilidad | La API deberá documentarse con la especificación OpenAPI. | Entregable D13. |

Cómo se verifica cada uno en la arquitectura: D06 §15.2 ([copia](../../trazabilidad/rnf-verificacion.md)). Los que se cubren con historias técnicas: D04 §10.2.
