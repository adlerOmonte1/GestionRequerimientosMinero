# Skills del proyecto

Procedimientos reutilizables para cualquier agente de IA (Codex, Cursor, Copilot, Gemini, Claude Code) y para las personas que trabajan en el repositorio. Cada carpeta tiene un `SKILL.md` en Markdown plano, con una cabecera `name` y `description`: si una herramienta no carga skills por sí sola, basta con pedirle que lea el archivo completo. Claude Code las encuentra por `.claude/skills`, un enlace a esta carpeta (se carga al abrir una sesión nueva).

Las skills **no son documentación del sistema**: no definen requerimientos, estados, tablas ni rutas. Dicen **cómo trabajar** con lo que ya está en `docs/`, que es la fuente de verdad. Si una skill y un documento de `docs/` se contradicen, manda `docs/`, y la skill se corrige.

## Catálogo

| Fase | Skill | Para qué | Salida |
|---|---|---|---|
| Contexto | [contexto-proyecto](contexto-proyecto/SKILL.md) | Punto de entrada: qué es el sistema, reglas de oro y qué skill usar | Orientación y skill siguiente |
| Construcción | [desarrollar-modulo](desarrollar-modulo/SKILL.md) | Construir un módulo (carpeta de app) completo: parte B hasta Postman y parte F en Angular, en pasos con puerta | Módulo en su rama con PR listo |
| Contexto | [leer-contexto-modulo](leer-contexto-modulo/SKILL.md) | Juntar todo lo documentado de un caso de uso antes de programar | Ficha de contexto |
| Planificación | [flujo-git-y-sprints](flujo-git-y-sprints/SKILL.md) | Issues, ramas, commits y PR por historia, con DoR y DoD | Issue, rama, PR |
| Entorno | [preparar-entorno](preparar-entorno/SKILL.md) | HT01: generar Django y Angular con sus herramientas y llevarlos a la estructura | Proyecto que corre en local |
| Backend | [crear-app-django](crear-app-django/SKILL.md) | Crear una de las 9 apps con sus capas | App vacía y registrada |
| Backend | [modelos-desde-er](modelos-desde-er/SKILL.md) | HT02: modelos y migraciones iguales al D07 | Migraciones verificadas |
| Backend | [maquina-estados](maquina-estados/SKILL.md) | Transiciones exactas del D03 §8 | Máquina y sus pruebas |
| Backend | [caso-de-uso-backend](caso-de-uso-backend/SKILL.md) | Implementar un caso de uso (función de un servicio por tema) | Servicio con pruebas |
| Backend | [eventos-auditoria-notificaciones](eventos-auditoria-notificaciones/SKILL.md) | Observer: auditoría, bandeja y Web Push | Eventos y suscriptores |
| Backend | [endpoint-api](endpoint-api/SKILL.md) | Exponer un caso de uso en `/api/v1/` | Vista, ruta y OpenAPI |
| Frontend | [feature-angular](feature-angular/SKILL.md) | Una feature con sus pantallas del D05 | Componentes y servicios |
| Frontend | [pedidos-sin-conexion](pedidos-sin-conexion/SKILL.md) | Borradores en IndexedDB y envío idempotente | Flujo offline probado |
| Calidad | [codigo-legible](codigo-legible/SKILL.md) | Que el código se entienda al leerlo: nombres, orden, recetas, vistas que no calculan (backend y frontend) | Código legible |
| Calidad | [solid-buenas-practicas-backend](solid-buenas-practicas-backend/SKILL.md) | SOLID, patrones (Strategy, State, Observer…) y convenciones en Python/Django | Código revisado |
| Calidad | [solid-buenas-practicas-frontend](solid-buenas-practicas-frontend/SKILL.md) | SOLID, patrones y convenciones en Angular/TypeScript | Código revisado |
| Calidad | [pruebas-desde-criterios](pruebas-desde-criterios/SKILL.md) | Una prueba por criterio de aceptación | Pruebas en rojo, luego en verde |
| Calidad | [validar-contra-docs](validar-contra-docs/SKILL.md) | Comparar el código con la documentación | Informe de diferencias |
| Documentación | [actualizar-docs](actualizar-docs/SKILL.md) | Cambiar la documentación antes que el código | Docs actualizados y validados |
| Documentación | [diagramas-mermaid](diagramas-mermaid/SKILL.md) | Escribir y mantener los diagramas en Mermaid | Diagramas que renderizan |
| Documentación | [revisar-trazabilidad](revisar-trazabilidad/SKILL.md) | Revisar la coherencia de toda la documentación | Informe de coherencia |

## Recorrido de una funcionalidad

```mermaid
flowchart LR
    A["contexto-proyecto"] --> M["desarrollar-modulo<br/>partes B y F"]
    M --> B["flujo-git-y-sprints<br/>issue y rama"]
    B --> C["leer-contexto-modulo"]
    C --> D["pruebas-desde-criterios<br/>pruebas en rojo"]
    D --> E["modelos-desde-er<br/>maquina-estados"]
    E --> F["caso-de-uso-backend<br/>eventos-auditoria-notificaciones"]
    S["codigo-legible<br/>solid-buenas-practicas"] -. se aplica en .-> F
    S -. se aplica en .-> H
    F --> G["endpoint-api"]
    G --> H["feature-angular<br/>pedidos-sin-conexion"]
    H --> I["validar-contra-docs"]
    I --> J["actualizar-docs"]
    J --> K["flujo-git-y-sprints<br/>commit y PR"]
    I -. diferencia en los docs .-> J
```

Antes de la primera funcionalidad: `preparar-entorno` (HT01) y `modelos-desde-er` (HT02). Al cerrar cada sprint: `revisar-trazabilidad`.

## Formato obligatorio de una skill

Todas siguen la misma forma, para que cualquier agente sepa dónde mirar. `scripts/docs/validar_docs.py` revisa la cabecera, las secciones y que existan los archivos que citan.

```markdown
---
name: nombre-de-la-carpeta
description: Qué hace y cuándo usarla, con las palabras con que el usuario lo pediría. Incluye «Úsala cuando…».
---

# Título

| Fase | Entradas | Salida |
|---|---|---|
| … | … | … |

## Meta
## Cuándo usarla
## Fuentes de verdad
## Procedimiento
## Reglas
## Lista de verificación
## Skills relacionadas
```

Secciones opcionales: `## Cuándo no usarla`, `## Plantilla`, `## Errores frecuentes`, `## Formato del informe`.

Reglas para escribir una skill:

- Cita la fuente de cada regla (D0x §n, RFxx, RNxx, ADR-xx). Si una regla no está en el expediente, se marca como «propuesta de esta base».
- Las rutas a documentos se escriben completas desde la raíz (`docs/…`), para que el validador las compruebe.
- No copia tablas de `docs/`: enlaza. La única excepción es un resumen corto que evita abrir un archivo en cada paso.
- Una skill por tarea. Si crece más de 250 líneas, el detalle va a `references/` dentro de su carpeta.
