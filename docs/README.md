# Documentación del sistema de pedidos y despachos mina–oficina (CONSMIN)

Esta carpeta es la fuente de verdad del proyecto. El código se valida contra ella. Si el código y la documentación no coinciden, se corrige primero la documentación (con el visto bueno del usuario) y después el código.

| Carpeta | Qué hay | Cuándo leerla |
|---|---|---|
| [expediente/](expediente) | D01 a D08 completos en Markdown, con sus figuras (`img/`) y fuentes draw.io (`drawio/`). | Para la cita exacta de cualquier dato. |
| [arquitectura/](arquitectura/README.md) | Una carpeta por tema: ADR, estructura, diseño, API, base de datos, seguridad, calidad, infraestructura. | Antes de crear cualquier archivo de código. |
| [plan-de-trabajo/](plan-de-trabajo/README.md) | Épicas, sprints, historias técnicas, definición de listo y terminado, flujo de trabajo con IA. | Para saber qué toca en cada sprint. |
| [trazabilidad/](trazabilidad/README.md) | Matrices HU ↔ caso de uso ↔ RF ↔ pantallas ↔ endpoints ↔ clases ↔ tablas. | Para revisar cobertura y el impacto de un cambio. |
| [pruebas/](pruebas/README.md) | Cómo se convierten los criterios de aceptación en pruebas. | Al escribir pruebas. |
| [diagramas/](diagramas/README.md) | Diagramas de todo el sistema en Mermaid: casos de uso, entidad-relación y estados. | Al validar modelos, estados o cobertura. |
| [modulos/](modulos/README.md) | M01 a M09: un módulo por épica, con `hu.md`, `requerimientos/`, `casos-de-uso/` y `diagramas/` (actividad y secuencia por caso de uso). | Al programar un módulo. |
| [glosario.md](glosario.md) | Términos y siglas (D03 §2.3). | Cuando un término no esté claro. |
| [pendientes.md](pendientes.md) | Todo lo que aún no está confirmado. | Antes de decidir algo que el expediente no dice. |

## Cifras de control

10 historias de usuario, 49 funcionalidades vigentes (una por caso de uso; CU-04.7 retirada), 202 criterios de aceptación, 186 puntos, 53 requerimientos funcionales vigentes (RF22 retirado), 22 no funcionales, 26 reglas de negocio, 33 pantallas, 29 tablas en el esquema `pedidos`, 17 ADR, 49 diagramas de secuencia, 9 de actividad, 1 de casos de uso y 1 entidad-relación. Historias técnicas: HT01, HT02 y HT03.

## Origen

Convertido desde los DOCX finales del expediente técnico del 16/12/2026. La versión de 49 historias del D04 está descartada y no se usa.
