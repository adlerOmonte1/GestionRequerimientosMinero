# ADR-04 · PostgreSQL 16 con esquema propio «pedidos», independiente

> Basada en el D06 §14, **corregida el 17/12/2026 por el ADR-18**: la versión del D06 leía las tablas `usuario` y `rol` de otro sistema; ahora el sistema es independiente, como pide el RNF17. Índice: [README.md](README.md).

| **Estado**                 | Aceptada; modificada por el ADR-18 (17/12/2026) |
|----------------------------|--------------------------------------------------|
| **Contexto**               | El RNF17 pide una base de datos independiente que siga las convenciones del sistema de ingresos de mineral de la empresa (nombres en español, códigos con reinicio anual, baja lógica y auditoría por operación), para integrarlos en el futuro. |
| **Decisión**               | PostgreSQL 16 con todas las tablas del sistema, incluidas `usuario` y `rol`, en el esquema propio «pedidos»; `search_path=pedidos,public` (en `public` solo están las extensiones `unaccent` y `pg_trgm`). Convenciones del sistema de ingresos de mineral. |
| **Alternativas evaluadas** | Tablas en `public`: se mezclarían con las de otro sistema si algún día comparten servidor. Leer las tablas de usuarios de otro sistema: descartado por el ADR-18. |
| **Consecuencias**          | Migraciones limitadas al esquema propio; el despliegue crea el esquema y los permisos. El sistema puede convivir en el mismo servidor que otro sin tocar sus tablas. |
| **Requerimientos**         | RNF17 |
| **Historias**              | HT02 |
