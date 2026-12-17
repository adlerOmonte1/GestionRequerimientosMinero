# M03 · Reglas de negocio que aplican

Tomadas del D03 §7 cuando los RF o los criterios de este módulo las citan. La columna «Dónde se aplica en el diseño» viene del D08 §10.1.

| Regla | Texto (D03) | Origen | Dónde se aplica en el diseño |
|---|---|---|---|
| RN02 | El estado del pedido es calculado por el sistema a partir de los estados de sus ítems; solo puede modificarse manualmente para anularlo. | D02, numeral 10.2 | — |
| RN07 | El reemplazo no es un estado: es una marca sobre un ítem POR_COMPRAR o EN_ALMACEN con la descripción del artículo sustituto, visible para la unidad minera antes de la llegada. | Análisis de estados | DecisionReemplazo, DecisionNoEnviar, ReevaluarNoEnviado |
| RN08 | Un ítem NO_ENVIADO siempre lleva motivo, permanece visible en el historial y en la Bandeja de no enviados, y puede reevaluarse en cualquier momento con comentario obligatorio; si el pedido estaba cerrado, la reevaluación lo reabre y su estado se recalcula. | Análisis de estados | DecisionReemplazo, DecisionNoEnviar, ReevaluarNoEnviado |
| RN22 | Si dos usuarios modifican al mismo tiempo el mismo ítem, pedido, despacho u orden, prevalece la primera operación registrada; la segunda se rechaza y se pide al usuario actualizar la información antes de volver a intentarlo. | Decisión de diseño (RN03) | RepositorioBase.bloquear, ConflictoVersion, erroresInterceptor |
| RN25 | El Personal de Oficina puede revertir una decisión de atención (POR_COMPRAR, EN_ALMACEN o POSTERGADO) y devolver el ítem a REGISTRADO, con comentario obligatorio; la decisión anterior queda en el historial. | Decisión de diseño | RevertirDecision y estado compuesto «Con decisión de atención» |
