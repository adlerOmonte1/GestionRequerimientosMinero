# Épicas y product backlog priorizado

> Copia fiel de [D04 5. ÉPICAS](../expediente/D04-product-backlog-historias-usuario.md).

## 5. ÉPICAS

| **Épica** | **Nombre**                   | **Objetivo**                                                                       | **Historias** | **Puntos** |
|-----------|------------------------------|------------------------------------------------------------------------------------|---------------|------------|
| E01       | Acceso, usuarios y catálogos | Controlar quién usa el sistema y mantener los catálogos base                       | 1             | 17         |
| E02       | Registro de pedidos          | Que la unidad minera registre sus pedidos sin perderlos, aun sin conexión          | 1             | 33         |
| E03       | Atención en la oficina       | Que la oficina lea, decida y gestione cada ítem con responsable y estado           | 2             | 40         |
| E04       | Despacho y traslado          | Registrar lo que se envía, en qué vehículo y con qué conductor, e imprimir la guía | 1             | 20         |
| E05       | Recepción y faltantes        | Confirmar lo recibido ítem por ítem y resolver faltantes y observaciones           | 1             | 10         |
| E06       | Mantenimiento de equipos     | Seguir cada equipo averiado, con estados, tiempos y responsables                   | 1             | 28         |
| E07       | Notificaciones y alertas     | Avisar a ambas sedes lo que requiere su atención                                   | 1             | 14         |
| E08       | Auditoría e historial        | Dejar constancia de cada operación y permitir consultarla                          | 1             | 16         |
| E09       | Reportes                     | Dar a la empresa información para el seguimiento y la toma de decisiones           | 1             | 10         |
|           | **Total**                    |                                                                                    | **10**        | **188**    |

*La épica E03 agrupa dos historias porque reúne la lectura de los pedidos y la decisión sobre cada ítem.*

*Los puntos de las historias técnicas (HT03: 5 puntos) se suman en la planificación por sprints (numeral 9).*

## 6. PRODUCT BACKLOG PRIORIZADO

El backlog se ordena por sprint previsto: lo esencial primero y, dentro de cada sprint, según las dependencias entre historias. Lo importante y lo deseable se ubican donde su dependencia lo permite y son lo primero que se difiere si la velocidad resulta menor a la prevista.

| **ID** | **Historia**                                          | **Épica** | **Prioridad** | **Pts** | **Sprints** | **Requerimientos**       |
|--------|-------------------------------------------------------|-----------|---------------|---------|-------------|--------------------------|
| HU01   | Acceder al sistema y administrar usuarios y catálogos | E01       | Esencial      | 17      | S1 a S5     | RF01 a RF04, RF48 a RF50 |
| HU02   | Registrar y gestionar los pedidos de la unidad minera | E02       | Esencial      | 33      | S1 a S4     | RF05 a RF13              |
| HU03   | Recibir y leer los pedidos en la oficina              | E03       | Esencial      | 7       | S1          | RF14, RF15               |
| HU09   | Consultar el historial y la auditoría                 | E08       | Esencial      | 16      | S1 a S5     | RF44 a RF47              |
| HU04   | Decidir y gestionar la atención de cada ítem          | E03       | Esencial      | 33      | S2 a S5     | RF16 a RF23              |
| HU08   | Recibir notificaciones y alertas                      | E07       | Esencial      | 14      | S2 a S5     | RF41 a RF43              |
| HU05   | Despachar con vehículo, conductor y guía impresa      | E04       | Esencial      | 20      | S3 a S5     | RF24 a RF28, RF54        |
| HU06   | Confirmar la recepción y resolver los faltantes       | E05       | Esencial      | 10      | S3 a S5     | RF29 a RF31              |
| HU07   | Seguir los equipos en mantenimiento                   | E06       | Esencial      | 28      | S4 a S5     | RF32 a RF40              |
| HU10   | Obtener reportes e indicadores                        | E09       | Importante    | 10      | S5          | RF51 a RF53              |

*La prioridad de cada historia es la más alta de sus funcionalidades; en el numeral 7 se indica cuáles son importantes o deseables.*
