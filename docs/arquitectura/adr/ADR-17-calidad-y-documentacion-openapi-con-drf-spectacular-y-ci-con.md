# ADR-17 · Calidad y documentación: OpenAPI con drf-spectacular y CI con GitHub Actions

> Copia fiel del D06 §14. Índice: [README.md](README.md).

| **Estado**                 | Propuesta – pendiente de confirmar por el usuario                                                                                             |
|----------------------------|-----------------------------------------------------------------------------------------------------------------------------------------------|
| **Contexto**               | Se exige documentar la API (RNF21) y gestionar el código con Git y registro de incidentes (RNF20).                                            |
| **Decisión**               | Esquema OpenAPI 3 generado con drf-spectacular; repositorio en GitHub con incidencias; GitHub Actions para pruebas y despliegue por etiqueta. |
| **Alternativas evaluadas** | Documentar la API a mano: se desactualiza. GitLab CI: equivalente, pero el proyecto ya usa GitHub.                                            |
| **Consecuencias**          | Documentación siempre al día y pruebas automáticas; los minutos gratuitos de GitHub Actions bastan para este proyecto.                        |
| **Requerimientos**         | RNF19, RNF20, RNF21                                                                                                                           |
| **Historias**              | HT01                                                                                                                                          |
