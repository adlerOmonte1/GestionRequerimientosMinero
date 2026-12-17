---
name: actualizar-docs
description: Registra en la documentación un cambio de requerimiento, criterio, diseño, tecnología o decisión antes de tocar el código, en el orden correcto (origen primero, copias después), regenerando los diagramas derivados, actualizando la trazabilidad y los pendientes, y validando todo con el script. Úsala cuando el usuario confirme un punto pendiente, cambie un criterio de aceptación, decida una versión o biblioteca, agregue una ruta, tabla o estado, cuando validar-contra-docs encuentre algo no documentado, o cuando diga «actualiza la documentación», «cambia el requerimiento», «registra la decisión», «nuevo ADR».
---

# Actualizar la documentación

| Fase | Entradas | Salida |
|---|---|---|
| Cada vez que algo cambia | La decisión del usuario, en sus palabras | Documentación coherente y validada |

## Meta

Que `docs/` siga siendo la fuente de verdad: todo cambio queda escrito, en el lugar correcto, antes del código.

## Cuándo usarla

- El usuario confirma o cambia algo del alcance, el diseño o las tecnologías.
- Se resuelve un punto de `docs/pendientes.md`.
- `validar-contra-docs` reporta algo «no documentado» que el usuario decide conservar.
- Al programar aparece una solución mejor que la documentada (optimización, refactorización, deuda técnica): la documentación es la base, no el techo, así que se propone, se registra aquí y luego se aplica.

## Cuándo no usarla

- Sin la confirmación explícita del usuario. Una idea del agente es una propuesta, no un cambio.

## Fuentes de verdad

| Qué | Dónde |
|---|---|
| Índice de la documentación | `docs/README.md` |
| Pendientes | `docs/pendientes.md` |
| Trazabilidad | `docs/trazabilidad/README.md` |
| Plantilla de ADR | `docs/arquitectura/adr/README.md` |
| Gestión del backlog | `docs/plan-de-trabajo/gestion-del-backlog.md` (D04 §11) |

## Qué se cambia según el tipo de cambio

| Cambio | Primero (origen) | Después (copias y derivados) | Documento del expediente afectado |
|---|---|---|---|
| Criterio o funcionalidad | `hu.md` del módulo | Caso de uso, su diagrama de secuencia, matriz de trazabilidad | D04 |
| RF, RNF o regla | `requerimientos/` del módulo | `docs/arquitectura/calidad/`, `docs/trazabilidad/requerimientos-funcionales.md` | D03 |
| Estado o transición | `docs/diagramas/estados.md` | Secuencias que lo usan | D03 §8, D08 §8 |
| Tabla o columna | Scripts SQL | `python3 scripts/docs/generar_er.py` | D07 |
| Ruta de la API | `docs/arquitectura/api/README.md` | Casos de uso y secuencias que la usan | D08 §6 |
| Pasos de un caso de uso | Su diagrama de secuencia | Actividad del módulo si cambia el flujo | — |
| Caso de uso nuevo o con otro actor | Archivo del caso de uso | `python3 scripts/docs/generar_casos_de_uso.py`, matriz, README del módulo | D04 |
| Tecnología o versión | `docs/arquitectura/estructura/tecnologias.md` | ADR si es una pieza nueva | D06 |
| Decisión de arquitectura | Nuevo `docs/arquitectura/adr/ADR-NN-*.md` | Fila en el índice de `adr/README.md` | D06 §14 |
| Pantalla | `docs/trazabilidad/pantallas.md` | Casos de uso que la nombran | D05 |
| Componente, tema o navegación del frontend | `docs/arquitectura/diseno/interfaces-frontend.md` | Pantallas que lo usan | D05 |
| Deuda técnica | Tabla «Deuda técnica registrada» de `docs/pendientes.md` | Issue en el backlog | — |

## Procedimiento

1. **Confirma** el cambio con el usuario y cita sus palabras.
2. **Cambia el origen** según la tabla.
3. **Propaga** a las copias y regenera los diagramas derivados.
4. **Pendientes:** marca el punto como resuelto en `docs/pendientes.md`, con fecha y decisión.
5. **Expediente:** los archivos de `docs/expediente/` no se editan (son copia de documentos firmados). Se anota en `docs/pendientes.md` que el documento necesita una versión nueva.
6. **Valida:**

   ```bash
   python3 scripts/docs/validar_docs.py
   ```

   Si toca diagramas, renderízalos también (`diagramas-mermaid`).
7. **Commit separado** del código: `docs(Mxx): …` (`flujo-git-y-sprints`).
8. Recién después, cambia código y pruebas.

## Reglas

- Nunca se cambia la documentación para que coincida con un código que ya se escribió sin decisión del usuario.
- Un cambio se hace una vez en su origen; las copias se actualizan, no se reescriben a mano con otro texto.
- Las cifras de control de `docs/README.md` se actualizan si cambian los totales.

## Lista de verificación

- [ ] Decisión del usuario citada.
- [ ] Origen cambiado y copias propagadas.
- [ ] Diagramas regenerados.
- [ ] Pendiente cerrado y versión del expediente anotada.
- [ ] Validador en 0.

## Skills relacionadas

- `diagramas-mermaid`, `revisar-trazabilidad`, `flujo-git-y-sprints`.
