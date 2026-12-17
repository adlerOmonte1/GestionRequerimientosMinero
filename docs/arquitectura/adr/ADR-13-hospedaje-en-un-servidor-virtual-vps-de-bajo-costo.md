# ADR-13 · Hospedaje en un servidor virtual (VPS) de bajo costo

> Copia fiel del D06 §14. Índice: [README.md](README.md).

| **Estado**                 | Propuesta – pendiente de confirmar por el usuario                                                                                                                                                                     |
|----------------------------|-----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| **Contexto**               | El D03 descartó los planes gratuitos porque suspenden el servicio por inactividad, no incluyen respaldos ni tareas programadas o eliminan la base al vencer (C05).                                                    |
| **Decisión**               | Un VPS Linux con Ubuntu 24.04 LTS. Recomendado: DigitalOcean Basic de 2 GiB (US\$12 al mes) en una región de Estados Unidos. Proveedor y plan pendientes de confirmar.                                                |
| **Alternativas evaluadas** | Hetzner CX23 (€5,99 al mes, solo Europa); DigitalOcean de 1 GiB (US\$6 al mes, poco margen); Oracle Always Free (gratis, con riesgo de recuperación por inactividad); Render gratuito (descartado). Ver sección 10.3. |
| **Consecuencias**          | Costo fijo bajo y control total; la empresa asume la administración del servidor (actualizaciones, firewall, monitoreo).                                                                                              |
| **Requerimientos**         | RNF08, RNF16                                                                                                                                                                                                          |
| **Historias**              | HT03                                                                                                                                                                                                                  |
