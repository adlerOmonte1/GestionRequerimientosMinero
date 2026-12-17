# ADR-02 · Backend con Django 5.2 LTS y Django REST Framework organizado en capas y patrones

> Copia fiel del D06 §14. Índice: [README.md](README.md).

| **Estado**                 | Aceptada                                                                                                                                                                                                    |
|----------------------------|-------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| **Contexto**               | El D03 fija Django y PostgreSQL y exige capas, principios SOLID y pruebas (RNF19).                                                                                                                          |
| **Decisión**               | Django 5.2 LTS (soporte hasta abril de 2028) con DRF; capas de presentación, servicios, dominio y acceso a datos; patrones Service Layer, Repository, State, Strategy, Template Method, Observer y Factory. |
| **Alternativas evaluadas** | FastAPI: más ligero, pero sin administración, sesiones ni ORM integrados. Django sin DRF: más código propio para serializar, paginar y documentar.                                                          |
| **Consecuencias**          | Reglas de negocio aisladas y probadas; algo más de código por la separación en capas.                                                                                                                       |
| **Requerimientos**         | RNF19, RNF21                                                                                                                                                                                                |
| **Historias**              | HU01–HU10                                                                                                                                                                                                   |
