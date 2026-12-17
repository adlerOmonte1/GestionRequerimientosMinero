# ADR-01 · Estilo de arquitectura: monolito modular con SPA, API REST y base de datos

> Copia fiel del D06 §14. Índice: [README.md](README.md).

| **Estado**                 | Aceptada                                                                                                                                                                                                                   |
|----------------------------|----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| **Contexto**               | Un solo desarrollador, 16 usuarios y ocho semanas de plazo (C02, C06). Se necesitan límites claros entre módulos sin la complejidad de operar varios servicios.                                                            |
| **Decisión**               | Una aplicación Angular que consume una única API Django dividida en módulos (apps) con fronteras definidas, y una sola base de datos PostgreSQL.                                                                           |
| **Alternativas evaluadas** | Microservicios por módulo: más despliegues, red y trazas que mantener sin beneficio a esta escala. Aplicación Django con plantillas del servidor: no permite PWA con trabajo sin conexión ni separa la interfaz de la API. |
| **Consecuencias**          | Despliegue simple y transacciones locales; los módulos podrían separarse más adelante si el sistema crece. Todo el sistema depende de un solo servidor (ver ADR-13 y ADR-14).                                              |
| **Requerimientos**         | RNF19                                                                                                                                                                                                                      |
| **Historias**              | Todas                                                                                                                                                                                                                      |
