# M05 · Reglas de negocio que aplican

Tomadas del D03 §7 cuando los RF o los criterios de este módulo las citan. La columna «Dónde se aplica en el diseño» viene del D08 §10.1.

| Regla | Texto (D03) | Origen | Dónde se aplica en el diseño |
|---|---|---|---|
| RN24 | Si la cantidad recibida de un ítem es menor que la despachada, el sistema divide la línea: lo recibido queda RECIBIDO (o RECIBIDO_CON_OBSERVACION) y la diferencia pasa a FALTANTE; no se admite una cantidad recibida mayor que la despachada. | Análisis de estados | DecisionParcial, DivisorLineas, ItemRepositorio.dividir |
