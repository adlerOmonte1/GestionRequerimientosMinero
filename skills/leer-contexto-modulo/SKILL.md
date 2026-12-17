---
name: leer-contexto-modulo
description: Junta todo lo documentado sobre un caso de uso, historia, RF o módulo (criterios, requerimientos, reglas, estados, diagrama de secuencia, endpoints, tablas, pantallas y pendientes) y lo resume en una ficha de contexto antes de escribir código o pruebas. Úsala al empezar cualquier tarea de implementación sobre HU01–HU10, CU-xx.y, RFxx o M01–M09, cuando el usuario diga «implementa…», «programa…», «haz el CU…», «qué necesito para…», o antes de pruebas-desde-criterios, caso-de-uso-backend o feature-angular.
---

# Leer el contexto de un módulo

| Fase | Entradas | Salida |
|---|---|---|
| Antes de programar | Un CU-xx.y, una HU, un RF o un módulo | Ficha de contexto aprobada por el usuario |

## Meta

Que el código se escriba con **toda** la información documentada a la vista y con los huecos identificados antes, no descubiertos a mitad del trabajo.

## Cuándo usarla

- Siempre antes de implementar o probar un caso de uso.
- Cuando el usuario nombra un RF o una pantalla y hay que saber a qué caso de uso pertenece.

## Cuándo no usarla

- Para tareas sin caso de uso (HT01, HT02): usa `preparar-entorno` o `modelos-desde-er`.

## Fuentes de verdad

| Qué | Dónde |
|---|---|
| Módulo de cada HU, RF y CU | `docs/modulos/README.md`, `docs/trazabilidad/matriz-hu-cu-rf.md` |
| Reglas del módulo | `docs/modulos/Mxx-*/AGENTS.md` |
| Criterios de aceptación | `docs/modulos/Mxx-*/casos-de-uso/CU-xx.y-*.md` (copia de `hu.md`) |
| Texto de cada RF | `docs/modulos/Mxx-*/requerimientos/RFxx.md` |
| Reglas de negocio y RNF del módulo | `requerimientos/reglas-negocio.md`, `requerimientos/no-funcionales.md` |
| Pasos, validaciones y respuestas | `docs/modulos/Mxx-*/diagramas/secuencia/CU-xx.y-*.md` |
| Flujo del módulo | `docs/modulos/Mxx-*/diagramas/actividad.md` |
| Estados | `docs/diagramas/estados.md` |
| Rutas y errores | `docs/arquitectura/api/README.md` |
| Tablas y relaciones | `docs/diagramas/entidad-relacion.md`, detalle en `docs/expediente/D07-diseno-base-datos.md` |
| Clases sugeridas | `docs/trazabilidad/diseno-por-historia.md` (orientativas) |
| Pantallas | `docs/trazabilidad/pantallas.md`, imágenes en `docs/expediente/img/D05/` |
| Criterios generales CG1–CG8 | `docs/plan-de-trabajo/definicion-de-listo-y-terminado.md` |
| Puntos abiertos | `docs/pendientes.md` |

## Procedimiento

1. **Ubica** el caso de uso. Desde una HU, RF o pantalla, búscalo en `docs/trazabilidad/matriz-hu-cu-rf.md`. Anota módulo, sprint y puntos.
2. **Lee en este orden**, sin saltar ninguno:
   1. `AGENTS.md` del módulo.
   2. El caso de uso completo: tabla de cabecera, criterios, endpoints, pantallas y diseño.
   3. Cada RF que cita.
   4. Las reglas de negocio (RNxx) y RNF que aparecen en los criterios.
   5. Su diagrama de secuencia: cada `alt` es una rama que el código debe tener.
   6. Los estados que toca, en `docs/diagramas/estados.md`.
3. **Cruza con el diseño:** rutas en la API, tablas en el diagrama entidad-relación, pantallas del D05.
4. **Busca pendientes:** cualquier punto de `docs/pendientes.md` que nombre estas rutas, tablas, pantallas o reglas. Las rutas del D08 §6 son propuesta (D08 §11 punto 1).
5. **Revisa dependencias:** ¿necesita algo de otro módulo que aún no existe? Mira el sprint de ese módulo en `docs/plan-de-trabajo/sprints.md`.
6. **Escribe la ficha** (formato abajo) y preséntala al usuario. No programes hasta que la apruebe o resuelva los huecos.

## Formato del informe

```markdown
## Contexto · CU-xx.y Nombre

**Historia:** HUxx · **Módulo:** Mxx · **Sprint:** n · **Puntos:** n · **Actor:** …
**RF:** RFxx, … · **Reglas:** RNxx, … · **RNF:** RNFxx, … · **CG aplicables:** CG1–CG8

### Criterios de aceptación
| CA | Resumen | Rama en la secuencia | Tipo de prueba |
|---|---|---|---|

### Diseño
- Endpoints: …
- Estados y transiciones: …
- Tablas: …
- Pantallas: Wxx …

### Archivos que se crearán o cambiarán
| Capa | Archivo |
|---|---|

### Pendientes que afectan
| Punto | Propuesta que se usará |
|---|---|

### Huecos (preguntas para el usuario)
- …
```

## Reglas

- No completes un hueco con una suposición: va a «Huecos» como pregunta.
- Cita siempre el código del criterio (`HU04 CA6.2`), nunca lo parafrasees sin código.
- Si el caso de uso y su diagrama de secuencia no coinciden, manda el caso de uso y el diagrama se corrige con `diagramas-mermaid`.

## Lista de verificación

- [ ] Los seis documentos del paso 2 leídos.
- [ ] Cada CA tiene su rama en la secuencia y un tipo de prueba previsto.
- [ ] Pendientes y huecos listados.
- [ ] Ficha aprobada por el usuario.

## Skills relacionadas

- Siguiente: `pruebas-desde-criterios`, después `caso-de-uso-backend`, `endpoint-api`, `feature-angular`.
- Si aparece una contradicción: `actualizar-docs`.
