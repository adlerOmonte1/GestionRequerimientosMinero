---
name: flujo-git-y-sprints
description: Planificación y entrega del trabajo con Git y GitHub siguiendo el D04 (Scrum con tablero Kanban): issues por historia y caso de uso con su definición de listo, ramas, commits convencionales que citan la HU y el CA, solicitudes de cambio (PR) con la definición de terminado, etiquetas de versión v0.1.0 a v1.0.0 y cierre de sprint. Prepara los comandos `git` y `gh` para que el autor los ejecute. Úsala cuando se hable de sprint, backlog, tablero, issue, tarea, rama, commit, PR, merge, versión, etiqueta, «qué toca ahora», «cierra el sprint» o «sube los cambios».
---

# Flujo de Git y sprints

| Fase | Entradas | Salida |
|---|---|---|
| Antes y después de cada funcionalidad | Sprint en curso y caso de uso | Issue, rama, commits y PR listos para revisar |

## Meta

Que cada cambio del repositorio se pueda rastrear hasta su historia y su criterio de aceptación, y que el avance del sprint se vea planificado y comprobable.

## Cuándo usarla

- Al iniciar un sprint o una funcionalidad: crear issues y rama.
- Al terminar: commits, PR y cierre del issue.
- Al cerrar un sprint o publicar una versión.

## Fuentes de verdad

| Qué | Dónde |
|---|---|
| Sprints, fechas y contenido | `docs/plan-de-trabajo/sprints.md` (D04 §9) |
| Épicas y backlog | `docs/plan-de-trabajo/epicas-y-backlog.md` |
| Tablero y gestión del backlog | `docs/plan-de-trabajo/gestion-del-backlog.md` (D04 §11) |
| Definición de listo y de terminado, CG1–CG8 | `docs/plan-de-trabajo/definicion-de-listo-y-terminado.md` (D04 §4.5 a §4.7) |
| Historias técnicas | `docs/plan-de-trabajo/historias-tecnicas.md` |
| Convenciones de Git | `docs/arquitectura/estructura/convenciones.md` §Git |
| Plantilla de PR | `.github/pull_request_template.md` |
| Plantillas de issue | `.github/ISSUE_TEMPLATE/` |

## Quién ejecuta

El agente **prepara** los comandos; el autor los **ejecuta**. El agente no hace `push`, no crea ni cierra issues o PR, ni etiqueta versiones sin que el usuario lo pida expresamente en ese momento.

## Procedimiento

### 1. Planificar (inicio del sprint)

1. Lee el sprint en `docs/plan-de-trabajo/sprints.md`: historias y RF que entran.
2. Pasa los RF a casos de uso con `docs/trazabilidad/matriz-hu-cu-rf.md`.
3. Comprueba la **definición de listo** de cada caso de uso: criterios claros, estimado, dependencias resueltas, prototipo de sus pantallas.
4. Prepara **un issue por caso de uso** con `.github/ISSUE_TEMPLATE/historia-de-usuario.md`:
   - Título: `CU-xx.y Nombre del caso de uso` (el mismo del archivo).
   - Cuerpo: HU, módulo, RF, enlace al caso de uso y la lista de sus CA como casillas.
   - Etiquetas propuestas: `historia`, `Mxx`, `sprint-n`.
5. Las historias técnicas (HT01, HT02, HT03) usan `historia-tecnica.md`.
6. Tablero (D04 §11): **Por hacer → En curso → En revisión → Hecho**, con límite de trabajo en curso.

### 2. Rama

Propuesta de esta base (`convenciones.md`): una rama por historia o caso de uso, en minúsculas.

| Tipo | Forma | Ejemplo |
|---|---|---|
| Funcionalidad | `huNN-descripcion-corta` | `hu02-registrar-pedido` |
| Historia técnica | `htNN-descripcion` | `ht01-entorno` |
| Corrección | `fix/huNN-caN.N` | `fix/hu04-ca2.3` |
| Solo documentación | `docs/descripcion` | `docs/secuencia-cu-04-1` |

```bash
git switch main && git pull
git switch -c hu02-registrar-pedido
```

### 3. Commits convencionales (D04 §4.6)

Forma: `tipo(ámbito): descripción en minúsculas (HUxx CAn.n)`.

| Tipo | Uso |
|---|---|
| `feat` | Comportamiento nuevo visible |
| `fix` | Corrige un criterio que fallaba |
| `test` | Solo pruebas |
| `refactor` | Sin cambio de comportamiento |
| `docs` | Solo documentación |
| `chore`, `ci`, `build` | Entorno, CI, dependencias |

Ámbito: la app del backend (`pedidos`, `atencion`…), la feature del frontend o `docs`.

```text
test(pedidos): pruebas de registrar pedido (HU02 CA1.1–CA1.6)
feat(pedidos): registrar pedido con ítems y código PED (HU02 CA1.1)
feat(pedidos): validar urgencia con motivo (HU02 CA1.3)
docs(M02): corrige secuencia de CU-02.1
```

Un commit = un paso que compila y deja las pruebas en un estado coherente. No mezcles documentación y código en un mismo commit salvo que el cambio de docs sea consecuencia directa.

### 4. Solicitud de cambio (PR)

1. Corre las pruebas y `python3 scripts/docs/validar_docs.py`.
2. Corre la skill `validar-contra-docs` y pega su resumen.
3. Llena `.github/pull_request_template.md`: HU, CU, criterios cubiertos, antes, después, cómo, lista de terminado.
4. Título del PR: igual al del issue. Cuerpo con `Closes #n`.
5. No se integra a `main` sin revisión y sin el CI en verde (D04 §4.6, RNF20).

```bash
gh pr create --title "CU-02.1 Registrar un pedido con sus ítems" --body-file /ruta/al/cuerpo.md
```

### 5. Cierre de sprint y versión

1. Comprueba la definición de terminado de cada caso de uso del sprint, incluidos CG1 a CG8.
2. Corre `revisar-trazabilidad`.
3. Anota puntos completados y velocidad real (D04 §11).
4. Etiqueta la versión del sprint (v0.1.0 a v0.4.0 incrementos internos, v1.0.0 la versión completa, D04 §9). Etiquetar dispara el despliegue (D06 §10.4).

```bash
git tag -a v0.1.0 -m "Sprint 1: acceso, registro de pedidos y auditoría base"
git push origin v0.1.0
```

## Reglas

- Nunca `git push --force` sobre `main`. Nunca secretos en un commit (HT01 CA3).
- Un issue escrito después para describir lo que ya se hizo no es planificación: si aparece trabajo no previsto, se crea un issue nuevo con su fecha real.
- El mensaje de commit cita el criterio, no lo parafrasea.
- Si un caso de uso no cumple la definición de listo, no entra al sprint: se avisa al usuario.

## Lista de verificación

- [ ] Issue por caso de uso, con sus CA como casillas.
- [ ] Rama con el nombre convenido.
- [ ] Commits convencionales que citan HU y CA.
- [ ] PR con la plantilla llena, `validar-contra-docs` adjunto y CI en verde.
- [ ] Al cerrar el sprint: DoD, trazabilidad, velocidad y etiqueta.

## Skills relacionadas

- Antes de programar: `leer-contexto-modulo`.
- Antes del PR: `validar-contra-docs`, `actualizar-docs`.
- Al cerrar el sprint: `revisar-trazabilidad`.
