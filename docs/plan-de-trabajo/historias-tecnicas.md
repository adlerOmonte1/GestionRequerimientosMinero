# Historias técnicas

> Copia fiel de [D04 8. HIST](../expediente/D04-product-backlog-historias-usuario.md).

## 8. HISTORIAS TÉCNICAS

Las historias técnicas no aportan una funcionalidad visible para un perfil, pero son necesarias para cumplir los requerimientos no funcionales y para que el sistema pueda construirse, probarse y operarse.

### HT01. Preparar el entorno de desarrollo y el repositorio

| **Descripción**                   | Crear el repositorio Git con la estrategia de ramas y la convención de commits, la estructura por capas del proyecto, el entorno local y la integración continua de pruebas.                                                                         |
|-----------------------------------|------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| **Requerimientos no funcionales** | RNF16, RNF19, RNF20                                                                                                                                                                                                                                  |
| **Sprint**                        | Sprint 0 (fase de diseño)                                                                                                                                                                                                                            |
| **CA1**                           | **Dado** el repositorio creado, **cuando** se clona en un equipo nuevo, **entonces** el sistema se ejecuta en local siguiendo el archivo de instrucciones, sin pasos no documentados.                                                                |
| **CA2**                           | **Dado** un cambio enviado al repositorio, **cuando** se publica, **entonces** las pruebas automáticas y la revisión de estilo se ejecutan y su resultado es visible.                                                                                |
| **CA3**                           | **Dada** la configuración del sistema, **cuando** se revisa el repositorio, **entonces** no contiene contraseñas ni claves, y la configuración se lee de variables de entorno, de modo que el mismo código se ejecuta en local y en la nube (RNF16). |

### HT02. Crear el esquema inicial de la base de datos

| **Descripción**                   | Crear el esquema propio de PostgreSQL con las convenciones del sistema de ingresos de mineral, la baja lógica y los códigos correlativos por año.                                                     |
|-----------------------------------|-------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| **Requerimientos no funcionales** | RNF12, RNF17, RNF18                                                                                                                                                                                   |
| **Sprint**                        | Sprint 0 (fase de diseño)                                                                                                                                                                             |
| **CA1**                           | **Dadas** las migraciones aplicadas, **cuando** se revisa la base de datos, **entonces** las tablas siguen las convenciones de nombres en español, baja lógica y claves definidas en el diseño (D07). |
| **CA2**                           | **Dados** dos pedidos creados el mismo año, aun en el mismo instante, **cuando** se consultan sus códigos, **entonces** son correlativos y no se repiten.                                             |
| **CA3**                           | **Dado** el primer pedido de un año nuevo, **cuando** se registra, **entonces** su correlativo se reinicia en 00001 (RN18).                                                                           |
| **CA4**                           | **Dada** la tabla de auditoría, **cuando** el usuario de la aplicación intenta actualizar o eliminar un registro en la base de datos, **entonces** la base de datos lo impide (RNF12).                |

### HT03. Desplegar en la nube y configurar respaldos

| **Descripción**                   | Desplegar el sistema en un servidor en la nube con HTTPS, tareas programadas y copias de respaldo diarias con prueba de restauración, y publicar la documentación de la API.                                                       |
|-----------------------------------|------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| **Requerimientos no funcionales** | RNF07, RNF08, RNF09, RNF21                                                                                                                                                                                                         |
| **Sprint**                        | Sprint 5                                                                                                                                                                                                                           |
| **CA1**                           | **Dado** el sistema desplegado, **cuando** se accede desde un dispositivo, **entonces** la conexión es HTTPS y la aplicación funciona igual que en local.                                                                          |
| **CA2**                           | **Dado** el servicio sin uso durante varias horas, **cuando** un usuario lo abre o vence el plazo de una alerta, **entonces** responde de inmediato y la alerta se emite, pues el servicio no se suspende por inactividad (RNF08). |
| **CA3**                           | **Dada** la copia de respaldo diaria, **cuando** se prueba su restauración en un entorno aparte, **entonces** la base de datos se recupera completa y la prueba queda documentada.                                                 |
| **CA4**                           | **Dada** la API, **cuando** se consulta su documentación, **entonces** describe todos los servicios disponibles (OpenAPI).                                                                                                         |

*Los demás requerimientos no funcionales (RNF01, RNF02, RNF03, RNF04, RNF05, RNF06, RNF10, RNF11, RNF13, RNF14, RNF15, RNF22) se verifican en cada historia mediante la definición de terminado.*
