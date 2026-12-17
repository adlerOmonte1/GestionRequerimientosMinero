# ADR-04 · PostgreSQL 16 con esquema propio «pedidos», compatible con la base de la tesis

> Copia fiel del D06 §14. Índice: [README.md](README.md).

| **Estado**                 | Aceptada                                                                                                                                     |
|----------------------------|----------------------------------------------------------------------------------------------------------------------------------------------|
| **Contexto**               | La base debe convivir con la de la tesis LogisticaMinera sin alterar sus tablas (RNF17).                                                     |
| **Decisión**               | Esquema «pedidos» para todas las tablas nuevas; public.usuario y public.rol como modelos managed=False; convenciones de nombres de la tesis. |
| **Alternativas evaluadas** | Base separada sin relación con la tesis: duplicaría usuarios. Tablas nuevas en public: riesgo de chocar con la tesis.                        |
| **Consecuencias**          | Migraciones limitadas al esquema propio; el despliegue debe crear el esquema y los permisos.                                                 |
| **Requerimientos**         | RNF17                                                                                                                                        |
| **Historias**              | HT02                                                                                                                                         |
