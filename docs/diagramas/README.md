# Diagramas del sistema

Diagramas que valen para todo el sistema, en Mermaid dentro de Markdown. GitHub los dibuja solos y cualquier IA los lee como texto, así que se puede pedir «valida este código contra los diagramas» sin depender de imágenes.

| Diagrama | Qué muestra | Cómo se mantiene |
|---|---|---|
| [casos-de-uso.md](casos-de-uso.md) | Los 49 casos de uso vigentes de los 9 módulos y sus 4 actores, en un solo diagrama | Se genera con `python3 scripts/docs/generar_casos_de_uso.py` desde `docs/modulos/*/casos-de-uso/` |
| [entidad-relacion.md](entidad-relacion.md) | Las 30 tablas con sus columnas y llaves: es el diagrama de clases de datos | Se genera con `python3 scripts/docs/generar_er.py` desde los scripts SQL del D07 |
| [estados.md](estados.md) | Máquinas de estado del ítem, del pedido, del despacho y de la orden de mantenimiento (D03 §8) | Se edita a mano; manda el D03 |

Los diagramas de cada módulo (actividad y uno de secuencia por caso de uso) están en `docs/modulos/Mxx-*/diagramas/`.

## Qué diagrama sirve para validar qué

| Al revisar… | Compara con… |
|---|---|
| Modelos y migraciones de Django | [entidad-relacion.md](entidad-relacion.md) |
| Transiciones de estado y pruebas de 409 | [estados.md](estados.md) |
| Un servicio, una vista o un componente | El diagrama de secuencia de su caso de uso: orden de pasos, validaciones, respuestas y criterios citados (CAx.y) |
| Que no falte una funcionalidad | [casos-de-uso.md](casos-de-uso.md) |

Las clases de servicios, vistas y componentes no tienen un diagrama de clases fijo: pueden reorganizarse al programar sin romper la documentación, mientras respeten las secuencias.

## Validar

```bash
python3 scripts/docs/validar_docs.py
```

Revisa enlaces rotos, bloques Mermaid sin tipo y que cada caso de uso tenga su diagrama de secuencia.
