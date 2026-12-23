# apps/despachos

| Campo | Valor |
|---|---|
| Módulo | [M04](../../../docs/modulos/M04-despacho-traslado/README.md), [M05](../../../docs/modulos/M05-recepcion-faltantes/README.md) |
| Historias | HU05, HU06 |
| Puede importar de | common, atencion, mantenimiento, catalogos (D08 §4.1, con la decisión B8: vehículos y choferes son catálogo) |
| Tablas | Las de sus historias en [diseno-por-historia.md](../../../docs/trazabilidad/diseno-por-historia.md) y [entidad-relacion.md](../../../docs/diagramas/entidad-relacion.md); se crean con la skill `modelos-desde-er` |

## Casos de uso

| Caso de uso | Nombre |
|---|---|
| [CU-05.1](../../../docs/modulos/M04-despacho-traslado/casos-de-uso/CU-05.1-registrar-vehiculos-con-su-conductor-habitual.md) | Registrar vehículos con su conductor habitual |
| [CU-05.2](../../../docs/modulos/M04-despacho-traslado/casos-de-uso/CU-05.2-registrar-un-despacho.md) | Registrar un despacho |
| [CU-05.3](../../../docs/modulos/M04-despacho-traslado/casos-de-uso/CU-05.3-imprimir-la-guia-de-despacho.md) | Imprimir la guía de despacho |
| [CU-05.4](../../../docs/modulos/M04-despacho-traslado/casos-de-uso/CU-05.4-consultar-salidas-y-llegadas-por-vehiculo.md) | Consultar salidas y llegadas por vehículo |
| [CU-05.5](../../../docs/modulos/M04-despacho-traslado/casos-de-uso/CU-05.5-anular-un-despacho.md) | Anular un despacho |
| [CU-06.1](../../../docs/modulos/M05-recepcion-faltantes/casos-de-uso/CU-06.1-confirmar-la-recepcion-item-por-item.md) | Confirmar la recepción ítem por ítem |
| [CU-06.2](../../../docs/modulos/M05-recepcion-faltantes/casos-de-uso/CU-06.2-devolver-los-faltantes-a-la-oficina.md) | Devolver los faltantes a la oficina |
| [CU-06.3](../../../docs/modulos/M05-recepcion-faltantes/casos-de-uso/CU-06.3-generar-la-reposicion-de-un-item-recibido-con-obse.md) | Generar la reposición de un ítem recibido con observación |

Cada uno tiene su diagrama de secuencia en `docs/modulos/<módulo>/diagramas/secuencia/`.

## Qué expone

| Ruta | Quién | Qué hace |
|---|---|---|
| `GET, POST /api/v1/despachos/` · `GET …/{codigo}/` | Ver: todos · registrar: Oficina, Mina | La mina solo hacia la oficina (CA2.6) |
| `GET …/{codigo}/guia/` | Oficina, Mina | Lo que se imprime (CU-05.3) |
| `POST …/{codigo}/confirmar-salida/` | Quien registró, Oficina | Ajusta la salida si nada se recibió (CA2.8) |
| `POST …/{codigo}/recepcion/` | Sede de destino | Anota cómo llegó cada línea, o pide la reposición (`reponer`) |
| `POST …/{codigo}/anular/` | Quien registró, Oficina, Administrador | Solo en tránsito y sin recepciones (CA5) |
| `GET /api/v1/vehiculos/{id}/historial/` | Oficina | Salidas y llegadas de un vehículo (CU-05.4) |

## Cómo mueve lo que no es suyo

`despachos` no importa `pedidos` (D08 §4.1). Los ítems se mueven con
`apps.atencion.services.traslado` y los equipos con
`apps.mantenimiento.services.ordenes.aplicar_evento_de_despacho`: ahí se bloquea, se cambia el
estado, se escribe el historial y se recalcula el pedido.

## Eventos que publica

`DespachoRegistrado`, `SalidaAjustada`, `RecepcionConfirmada`, `FaltanteRegistrado` (sin auditoría
propia), `ReposicionSolicitada` y `DespachoAnulado`. Los guarda `auditoria`; los avisos los arma
`notificaciones`.

## Capas

```text
models/        tablas del D07 (un archivo por agregado)
repositories/  consultas de solo lectura (vigentes, todos, existe_…)
services/      estados, registro, salida, recepcion, reposicion, anulacion, consultas, eventos, validadores
serializers/   formato JSON
views/         ViewSets: entrada y salida HTTP
tests/         una prueba por criterio de aceptación
```

`views → services → repositories → models` (ADR-20). Reglas de escritura: skills `codigo-legible` y `solid-buenas-practicas-backend`.
