# M04 · Reglas de negocio que aplican

Tomadas del D03 §7 cuando los RF o los criterios de este módulo las citan. La columna «Dónde se aplica en el diseño» viene del D08 §10.1.

| Regla | Texto (D03) | Origen | Dónde se aplica en el diseño |
|---|---|---|---|
| RN23 | Si en un despacho se indica para un ítem una cantidad menor que la de su línea, el sistema divide la línea: la parte enviada pasa a DESPACHADO y el saldo permanece EN_ALMACEN, ligado al ítem original. | Análisis de estados | DecisionParcial, DivisorLineas, ItemRepositorio.dividir |
