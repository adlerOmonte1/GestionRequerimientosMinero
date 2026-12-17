# M06 · Reglas de negocio que aplican

Tomadas del D03 §7 cuando los RF o los criterios de este módulo las citan. La columna «Dónde se aplica en el diseño» viene del D08 §10.1.

| Regla | Texto (D03) | Origen | Dónde se aplica en el diseño |
|---|---|---|---|
| RN26 | Un equipo no puede tener más de una orden de mantenimiento abierta; una nueva falla de un equipo ya reparado genera una orden nueva, y el historial del equipo reúne todas sus órdenes. Un equipo dado de baja no admite nuevas órdenes. | Análisis de estados | ReportarFalla, OrdenRepositorio.abierta_de e índice único del D07 |
