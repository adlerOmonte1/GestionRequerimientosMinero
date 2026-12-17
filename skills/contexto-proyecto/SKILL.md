---
name: contexto-proyecto
description: Punto de entrada al sistema de pedidos y despachos mina–oficina de CONSMIN. Explica qué es el sistema, cómo está organizado el monorepositorio y la documentación, las reglas de oro y qué skill corresponde a cada tarea. Úsala al iniciar cualquier sesión de trabajo en este repositorio, cuando el usuario pregunte «de qué trata el proyecto», «por dónde empiezo», «qué sigue», «en qué sprint estamos», o antes de cualquier otra skill si no se tiene el contexto cargado.
---

# Contexto del proyecto

| Fase | Entradas | Salida |
|---|---|---|
| Inicio de cualquier tarea | La petición del usuario | Contexto cargado y la skill que corresponde |

## Meta

Que cualquier agente o persona entienda en pocos minutos qué se construye, dónde está cada cosa y con qué reglas, para que el resto del trabajo parta de la documentación y no de suposiciones.

## Cuándo usarla

- Al empezar una sesión o una tarea nueva.
- Cuando no está claro qué skill aplicar.
- Cuando el usuario pide un resumen del estado del proyecto.

## Fuentes de verdad

| Necesito | Archivo |
|---|---|
| Reglas para agentes de IA | `AGENTS.md` |
| Índice de la documentación | `docs/README.md` |
| Módulos M01 a M09 | `docs/modulos/README.md` |
| Diagramas de todo el sistema | `docs/diagramas/README.md` |
| Arquitectura por temas | `docs/arquitectura/README.md` |
| Sprints y fechas | `docs/plan-de-trabajo/sprints.md` |
| Lo que falta confirmar | `docs/pendientes.md` |
| Catálogo de skills | `skills/README.md` |

## El sistema en una página

- **Qué:** sistema web para que la unidad minera registre pedidos (aun sin señal), la oficina los atienda ítem por ítem, se despachen con vehículo, conductor y guía, la mina confirme la recepción y se siga el mantenimiento de los equipos (D01, D03).
- **Usuarios:** tres perfiles, Personal de Unidad Minera, Personal de Oficina y Administrador (RF02).
- **Alcance:** 10 historias, 49 funcionalidades vigentes (un caso de uso cada una), 202 criterios de aceptación, 53 RF vigentes, 22 RNF, 26 reglas de negocio, 3 historias técnicas (`docs/README.md`).
- **Arquitectura:** monolito modular. Angular SPA/PWA, API Django 5.2 LTS + DRF en capas, PostgreSQL 16 con esquema `pedidos`, Docker Compose en un VPS (ADR-01 a ADR-04, ADR-12, ADR-13).
- **Estado:** diseño cerrado (Sprint 0, D01 a D08). `backend/` y `frontend/` están vacíos hasta la HT01.

## Cómo está organizado el repositorio

```text
AGENTS.md      reglas para agentes (CLAUDE.md solo lo importa)
docs/          fuente de verdad
  expediente/    D01–D08 firmados, en Markdown (no se editan)
  arquitectura/  una carpeta por tema: adr, estructura, diseno, api, base-de-datos, seguridad, calidad, infraestructura
  diagramas/     casos de uso, entidad-relación y estados de todo el sistema
  modulos/       M01–M09: hu.md, requerimientos/, casos-de-uso/, diagramas/ (actividad y secuencia por CU), AGENTS.md
  plan-de-trabajo/ trazabilidad/ pruebas/ pendientes.md glosario.md
skills/        estas skills
scripts/docs/  validador y generadores de diagramas
backend/ frontend/  vacíos hasta la HT01
```

## Reglas de oro

1. **La documentación manda.** Se programa solo lo que está en `docs/`. Si falta, es ambiguo o se contradice: detente, busca en `docs/pendientes.md`, y si no está, anótalo y pregunta (`AGENTS.md`).
2. **Primero los docs, después el código.** Un cambio de comportamiento empieza en la documentación, con la confirmación del usuario (skill `actualizar-docs`).
3. **Los criterios de aceptación no se tocan** para que una prueba pase.
4. **El expediente no se edita.** `docs/expediente/` es copia de los DOCX firmados.
5. **Base, no techo:** lo documentado se hace bien; una mejora (optimización, refactorización, deuda técnica, requerimiento nuevo) se propone, se registra en `docs/` y luego se aplica.
6. **Nada fuera de lo permitido:** ni tecnologías fuera de `docs/arquitectura/estructura/tecnologias.md`, ni estados, tablas o rutas fuera del D03, D07 y D08.

## Procedimiento

1. Lee `AGENTS.md` completo.
2. Identifica el tipo de tarea y elige la skill:

   | Si la tarea es… | Usa |
   |---|---|
   | Planificar un sprint, crear issues, ramas, commits o PR | `flujo-git-y-sprints` |
   | Preparar el entorno, generar Django o Angular (HT01) | `preparar-entorno` |
   | Crear modelos o migraciones (HT02) | `modelos-desde-er` |
   | Implementar un caso de uso CU-xx.y | `leer-contexto-modulo` y luego las de backend y frontend |
   | Escribir pruebas | `pruebas-desde-criterios` |
   | Revisar código terminado | `validar-contra-docs` |
   | Cambiar un requerimiento, criterio o decisión | `actualizar-docs` |
   | Dibujar o corregir un diagrama | `diagramas-mermaid` |
   | Revisar que toda la documentación sea coherente | `revisar-trazabilidad` |

3. Ubica el sprint en curso en `docs/plan-de-trabajo/sprints.md` y confirma que la tarea le pertenece.
4. Revisa `docs/pendientes.md` por puntos que afecten la tarea.

## Reglas

- No asumas el estado del código: compruébalo en el repositorio.
- No resumas `docs/` de memoria: cita el archivo y la sección.
- Fechas en hora de Lima (America/Lima). El sistema muestra `dd/mm/aaaa hh:mm` (CG7).

## Lista de verificación

- [ ] `AGENTS.md` leído.
- [ ] Skill siguiente elegida y nombrada al usuario.
- [ ] Sprint y pendientes revisados para esta tarea.

## Skills relacionadas

Todas: esta skill solo orienta. La siguiente casi siempre es `leer-contexto-modulo` o `flujo-git-y-sprints`.
