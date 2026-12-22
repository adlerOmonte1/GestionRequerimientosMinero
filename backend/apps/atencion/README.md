# apps/atencion

| Campo | Valor |
|---|---|
| Módulo | [M03](../../../docs/modulos/M03-atencion-oficina/README.md) |
| Historias | HU03, HU04 |
| Puede importar de | common, pedidos (D08 §4.1) |
| Tablas | Las de sus historias en [diseno-por-historia.md](../../../docs/trazabilidad/diseno-por-historia.md) y [entidad-relacion.md](../../../docs/diagramas/entidad-relacion.md); se crean con la skill `modelos-desde-er` |

## Casos de uso

| Caso de uso | Nombre |
|---|---|
| [CU-03.1](../../../docs/modulos/M03-atencion-oficina/casos-de-uso/CU-03.1-ver-la-bandeja-de-pendientes-de-la-oficina.md) | Ver la bandeja de pendientes de la oficina |
| [CU-03.2](../../../docs/modulos/M03-atencion-oficina/casos-de-uso/CU-03.2-registrar-la-lectura-de-un-pedido.md) | Registrar la lectura de un pedido |
| [CU-04.1](../../../docs/modulos/M03-atencion-oficina/casos-de-uso/CU-04.1-decidir-la-atencion-de-cada-item.md) | Decidir la atención de cada ítem |
| [CU-04.2](../../../docs/modulos/M03-atencion-oficina/casos-de-uso/CU-04.2-asignar-y-reasignar-responsables.md) | Asignar y reasignar responsables |
| [CU-04.3](../../../docs/modulos/M03-atencion-oficina/casos-de-uso/CU-04.3-marcar-un-item-como-comprado.md) | Marcar un ítem como comprado |
| [CU-04.4](../../../docs/modulos/M03-atencion-oficina/casos-de-uso/CU-04.4-atender-parcialmente-un-item.md) | Atender parcialmente un ítem |
| [CU-04.5](../../../docs/modulos/M03-atencion-oficina/casos-de-uso/CU-04.5-marcar-un-item-como-no-enviado-y-reevaluarlo.md) | Marcar un ítem como no enviado y reevaluarlo |
| [CU-04.6](../../../docs/modulos/M03-atencion-oficina/casos-de-uso/CU-04.6-postergar-un-item.md) | Postergar un ítem |
| [CU-04.7](../../../docs/modulos/M03-atencion-oficina/casos-de-uso/CU-04.7-registrar-el-monto-de-lo-comprado.md) | ~~Registrar el monto de lo comprado~~ Retirado (17/12/2026) |
| [CU-04.8](../../../docs/modulos/M03-atencion-oficina/casos-de-uso/CU-04.8-conocer-el-estado-calculado-del-pedido.md) | Conocer el estado calculado del pedido |

Cada uno tiene su diagrama de secuencia en `docs/modulos/<módulo>/diagramas/secuencia/`.

## Capas

```text
models/        asignacion_item: quién compra o separa cada ítem (RF17)
repositories/  bandeja de la oficina, ítems atendidos y responsables vigentes (solo lectura)
services/      decisiones (Strategy), compras, reevaluacion, lectura, responsables, cambios y validadores
serializers/   entrada (formato) y salida (bandeja, encargos y no enviados)
views/         acciones del ítem, bandeja, lectura y listados
tests/         una prueba por criterio de aceptación
```

`views → services → repositories → models` (ADR-20). Los pedidos, ítems, consultas y lecturas son de `apps.pedidos`; dividir una línea también (`pedidos/services/divisor.py`), porque los despachos del módulo 8 la usarán.

## Cómo se decide un ítem

`decidir_atencion` bloquea el pedido y el ítem (RN22), comprueba que su estado admita la decisión (D03 §8.1) y aplica una fila de `ESTRATEGIAS`: cada decisión valida sus datos y cambia el ítem. Atender en parte valida las dos partes, divide la línea y aplica una estrategia a cada una. Todo ocurre en una transacción, con su línea de tiempo, su auditoría y el estado del pedido recalculado.

## Tareas programadas

```bash
docker compose exec api python manage.py reactivar_postergados
```

Devuelve a REGISTRADO los ítems postergados cuya fecha llegó (CA6.3). El servicio `cron` que la correrá a las 00:05 de Lima (ADR-11) todavía no existe ([pendientes](../../../docs/pendientes.md), P-13).
