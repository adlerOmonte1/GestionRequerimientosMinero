---
name: validar-contra-docs
description: Revisa el código terminado de un caso de uso, una app o una feature contra la documentación (criterios, diagrama de secuencia, estados, API, modelo de datos, reglas de negocio, dependencias entre apps, tecnologías, criterios generales CG1–CG8 y definición de terminado) y entrega un informe de cumple, no cumple y no documentado, sin arreglar nada. Úsala cuando el usuario diga «valida», «revisa contra la documentación», «¿cumple?», «revisa el código», «antes del PR», «¿está terminado?», o al terminar cada caso de uso.
---

# Validar contra la documentación

| Fase | Entradas | Salida |
|---|---|---|
| Al terminar un caso de uso, antes del PR | Código y pruebas | Informe con diferencias y su referencia |

## Meta

Saber con certeza si el código hace lo que dice la documentación, y nada más, antes de integrarlo.

## Cuándo usarla

- Al terminar cada caso de uso, app o feature.
- Antes de cada PR y al cerrar un sprint.

## Fuentes de verdad

Las mismas de `leer-contexto-modulo`, más:

| Qué | Dónde |
|---|---|
| Definición de terminado y CG1–CG8 | `docs/plan-de-trabajo/definicion-de-listo-y-terminado.md` |
| Dependencias entre apps | `docs/arquitectura/estructura/estructura-monorepo.md` |
| Tecnologías permitidas | `docs/arquitectura/estructura/tecnologias.md` |
| Seguridad | `docs/arquitectura/seguridad/README.md` |
| Pendientes | `docs/pendientes.md` |

## Procedimiento

Revisa en este orden y anota cada hallazgo con archivo, línea y referencia del documento:

| # | Revisión | Contra qué | Cómo |
|---|---|---|---|
| 1 | Cada CA tiene su prueba y pasa | Caso de uso | Busca `test_huNN_caN_N` por cada CA y corre las pruebas |
| 2 | Cada `alt` de la secuencia tiene su rama | Diagrama de secuencia | Recorre el diagrama paso a paso junto al servicio |
| 3 | Respuestas HTTP iguales | Secuencia y tabla de la API | 201/200/400/403/409 en el lugar correcto |
| 4 | Ruta, método y perfiles | `docs/arquitectura/api/README.md` | Compara la URL y la clase `Puede…` de `common/permisos.py` |
| 5 | Transiciones exactas | `docs/diagramas/estados.md` | Compara `TRANSICIONES` fila por fila |
| 6 | Modelos iguales a la base | `docs/diagramas/entidad-relacion.md` | Tablas, columnas, FK, `version` |
| 7 | Reglas de negocio aplicadas | `docs/arquitectura/calidad/reglas-negocio.md` | Cada RN citado en el CU tiene su código y prueba |
| 8 | Capas y dependencias | `estructura-monorepo.md` | Ninguna vista con reglas, ninguna importación fuera de la tabla |
| 9 | Transacción, auditoría y push | D08 §3.4 | Auditoría dentro de la transacción, push en `on_commit` |
| 10 | CG1–CG8 | DoD | Uno por uno |
| 11 | Tecnologías | `tecnologias.md` | Ninguna dependencia nueva sin ADR |
| 12 | Marcas `PENDIENTE:` | `docs/pendientes.md` | Cada marca cita un punto que existe |
| 13 | Documentación | Todo `docs/` | `python3 scripts/docs/validar_docs.py` en 0 |

## Formato del informe

```markdown
## Validación · CU-xx.y Nombre

**Resultado:** cumple / no cumple (n hallazgos)

### Cumple
- CA1.1 a CA1.6 con prueba en verde.
- …

### No cumple
| # | Archivo:línea | Dice la documentación | Hace el código |
|---|---|---|---|

### No documentado
| Archivo:línea | Qué hace | Propuesta (quitar o documentar) |
|---|---|---|

### Verificación manual pendiente
- CA1.6 (RNF01): medición con usuarios.
```

## Reglas

- **No arregla nada.** Informa; el arreglo es otra tarea, con el visto bueno del usuario.
- Lo «no documentado» no se acepta en silencio: se quita o se documenta con `actualizar-docs`.
- Si la documentación está mal, no se ajusta el código a escondidas: se reporta.

## Lista de verificación

- [ ] Las 13 revisiones hechas.
- [ ] Cada hallazgo con referencia exacta.
- [ ] Informe entregado al usuario y adjunto al PR.

## Skills relacionadas

- Antes: `caso-de-uso-backend`, `endpoint-api`, `feature-angular`.
- Después: `actualizar-docs` si la documentación cambia, `flujo-git-y-sprints` para el PR.
