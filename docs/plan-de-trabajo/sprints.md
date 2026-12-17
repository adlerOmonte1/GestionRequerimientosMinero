# Planificación por sprints

> Copia fiel de [D04 9. PLAN](../expediente/D04-product-backlog-historias-usuario.md).

## 9. PLANIFICACIÓN POR SPRINTS

La planificación parte de una velocidad de referencia de 40 puntos por sprint. Es una hipótesis inicial que se recalibrará con los resultados del Sprint 1; si la velocidad real resulta menor, se difieren primero las funcionalidades deseables e importantes. Cada sprint dura una semana, salvo el Sprint 5, termina con un incremento funcional y se cierra con una revisión con el patrocinador y los usuarios clave.

| **Sprint**        | **Fechas**               | **Objetivo**                                                                                                                                                | **Historias**                                                                                                           | **Pts** | **Versión** |
|-------------------|--------------------------|-------------------------------------------------------------------------------------------------------------------------------------------------------------|-------------------------------------------------------------------------------------------------------------------------|---------|-------------|
| Sprint 0 – Diseño | 30/11/2026 al 16/12/2026 | Prototipos, arquitectura, base de datos, diseño detallado y entorno de trabajo preparado                                                                    | HT01, HT02                                                                                                              | —       | —           |
| Sprint 1          | 17/12/2026 al 23/12/2026 | Acceso, registro de pedidos y auditoría base: la unidad minera registra pedidos y la oficina los ve y los lee                                               | HU01: RF01 a RF04, RF48; HU02: RF05, RF06, RF13; HU03: RF14, RF15; HU09: RF44                                           | 37      | v0.1.0      |
| Sprint 2          | 24/12/2026 al 30/12/2026 | Atención en la oficina y avisos: la oficina recibe un aviso de cada pedido nuevo, decide, asigna y compra cada ítem; los pedidos funcionan sin conexión     | HU02: RF08, RF09, RF12; HU04: RF16 a RF18, RF23; HU08: RF41                                                             | 39      | v0.2.0      |
| Sprint 3          | 31/12/2026 al 06/01/2027 | Despacho y recepción: se despacha con guía impresa, se recibe ítem por ítem y se gestionan faltantes                                                        | HU02: RF11; HU04: RF19, RF20; HU05: RF24 a RF27; HU06: RF29, RF30; HU09: RF45                                           | 41      | v0.3.0      |
| Sprint 4          | 07/01/2027 al 13/01/2027 | Mantenimiento de equipos y mejoras del registro: seguimiento completo de equipos, bandeja de notificaciones, sugerencias del catálogo y corrección de ítems | HU01: RF49; HU02: RF07, RF10; HU04: RF21; HU07: RF32 a RF39; HU08: RF42                                                 | 38      | v0.4.0      |
| Sprint 5          | 14/01/2027 al 22/01/2027 | Reportes, búsquedas, alertas, anulación de despachos, despliegue en la nube y estabilización: versión 1.0 funcional                                         | HU01: RF50; HU04: RF22; HU05: RF28, RF54; HU06: RF31; HU07: RF40; HU08: RF43; HU09: RF46, RF47; HU10: RF51 a RF53; HT03 | 38      | v1.0.0      |

*El Sprint 3 suma 41 puntos, uno por encima de la velocidad de referencia; el desvío está dentro del margen de la estimación y se revisará con la velocidad real de los sprints anteriores.*

*Los sprints 2 y 3 incluyen los feriados nacionales del 25 de diciembre y del 1 de enero. Si la velocidad real de esos sprints resulta menor, el saldo se traslada al Sprint 5, que dura nueve días (del 14 al 22 de enero de 2027) para coincidir con el hito de la versión 1.0 del acta de inicio (D01).*

El backlog suma 188 puntos en historias de usuario y 5 en historias técnicas de los sprints de construcción. Las 38 funcionalidades esenciales suman 156 puntos; las 11 importantes, 30; y la deseable, 2. Si fuese necesario recortar, el margen de maniobra es de 32 puntos, sin afectar lo esencial.

Las versiones 0.1.0 a 0.4.0 son incrementos internos que se demuestran a los usuarios; la versión 1.0.0 es la primera versión completa, con la que se inicia el despliegue y cierre (25/01/2027 al 29/01/2027).
