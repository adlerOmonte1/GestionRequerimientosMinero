# AGENTS.md

Instrucciones para cualquier agente de IA (formato abierto [AGENTS.md](https://agents.md), lo leen Codex, Cursor, Copilot, Gemini y otros). Claude Code lo carga a través de `CLAUDE.md`, que solo contiene `@AGENTS.md`. Cada módulo tiene además su propio `AGENTS.md` en `docs/modulos/Mxx-*/`.

Sistema web de pedidos y despachos entre la unidad minera y la oficina de CONSMIN. Monorepositorio con `backend/` (Django 5.2 LTS + DRF, PostgreSQL 16), `frontend/` (Angular SPA/PWA) y `docs/`.

## Regla de oro

La documentación de `docs/` es la fuente de verdad. Programa solo lo que está documentado. Si algo falta, es ambiguo o se contradice:

1. Detente y no inventes.
2. Busca en `docs/pendientes.md`. Si está ahí, usa la propuesta del documento y marca el código con `# PENDIENTE: <referencia>` (o `// PENDIENTE:` en TypeScript).
3. Si no está, agrégalo a `docs/pendientes.md` y pregunta al usuario.

Corrige primero la documentación y después el código, nunca al revés. No cambies un criterio de aceptación para que una prueba pase.

**La documentación es la base, no el techo.** Lo documentado se construye bien y completo. Si aparece una forma mejor (optimización, refactorización, deuda técnica, un requerimiento nuevo), se aplica: primero se propone al usuario, se registra en `docs/` (o en un ADR) y después se cambia el código. Nunca se mejora en silencio, y nunca se mantiene una solución peor solo porque ya estaba escrita.

## Antes de tocar código

- Lee el `AGENTS.md` del módulo en `docs/modulos/Mxx-*/` y el caso de uso que vas a implementar.
- Usa la skill `leer-contexto-modulo` para juntar el contexto completo.
- Cada caso de uso se llama `CU-<historia>.<funcionalidad>` (CU-04.6 = HU04, funcionalidad 6) y sus escenarios son los criterios de aceptación `HU04 CA6.1`…

## Mapa

| Necesito | Dónde |
|---|---|
| Qué hace una funcionalidad | `docs/modulos/Mxx-*/casos-de-uso/` y `hu.md` |
| Texto exacto de un RF, RNF o regla | `docs/modulos/Mxx-*/requerimientos/`, `docs/arquitectura/calidad/reglas-negocio.md`, `docs/arquitectura/calidad/requerimientos-no-funcionales.md` |
| Pasos, validaciones y respuestas de un caso de uso | `docs/modulos/Mxx-*/diagramas/secuencia/CU-xx.y-*.md` |
| Flujo completo de un módulo | `docs/modulos/Mxx-*/diagramas/actividad.md` |
| Estados y transiciones | `docs/diagramas/estados.md` (D03 §8) |
| Tablas, columnas y relaciones | `docs/diagramas/entidad-relacion.md` (generado del SQL) |
| Todos los casos de uso y actores | `docs/diagramas/casos-de-uso.md` |
| Rutas de la API y errores | `docs/arquitectura/api/README.md` (D08 §6 y §3.3) |
| Capas y patrones | `docs/arquitectura/diseno/diseno-detallado.md` (D08; sus clases de código son orientativas) |
| Detalle de cada columna | `docs/expediente/D07-diseno-base-datos.md` y `docs/arquitectura/base-de-datos/scripts-sql/02_tablas.sql` |
| Pantallas | `docs/trazabilidad/pantallas.md` y `docs/expediente/img/D05/` |
| Componentes, tema y navegación del frontend | `docs/arquitectura/diseno/interfaces-frontend.md` |
| Cómo crear el entorno, con todos los comandos | `docs/arquitectura/infraestructura/guia-entorno-desarrollo.md` |
| Tecnologías permitidas | `docs/arquitectura/estructura/tecnologias.md` |
| Qué toca en este sprint | `docs/plan-de-trabajo/sprints.md` |
| Cita exacta del expediente | `docs/expediente/D0x-*.md` |

## Arquitectura en corto

- Monolito modular. Backend en capas: `views → services → domain → repositories → models`. Cada capa llama solo a la de abajo. Las vistas no tienen reglas de negocio ni cambian el campo `estado`.
- Apps: `cuentas`, `catalogos`, `pedidos`, `atencion`, `despachos`, `mantenimiento`, `notificaciones`, `auditoria`, `reportes`, más `core`. Respeta las dependencias de `docs/arquitectura/estructura/estructura-monorepo.md` (D08 §4.1).
- Cada app tiene carpetas por capa: `migrations/ models/ repositories/ domain/ services/ serializers/ views/ tests/` y `apps.py filters.py permissions.py urls.py`.
- Patrones (D06 §7.2, D08 §3.2): Template Method (`CasoDeUso.ejecutar`), Observer (eventos → auditoría y notificaciones), State (máquinas de estado), Strategy (7 decisiones de atención), Factory (códigos PED/DES/MAN-AAAA-NNNNN), Repository, Service Layer. SOLID en todo.
- Cada caso de uso corre en `transaction.atomic()`, audita en la misma transacción y envía el push en `transaction.on_commit()`.
- Concurrencia optimista con `version` (409 `ConflictoVersion`). Baja lógica, sin `DELETE` (RN19).
- API: `/api/v1/`, rutas en español y plural, cambios de estado como `POST` con nombre, paginación de 20, mensajes de error en español.
- Base: esquema `pedidos`, `search_path=pedidos,public`; `public.usuario` y `public.rol` de la tesis LogisticaMinera con `managed=False`.
- Frontend: features con carga diferida, `CrudServiceBase<T>`, guards de sesión y perfil (solo ayuda de navegación), interceptores de credenciales, errores y conexión. Sin conexión solo se guardan borradores de pedidos con `uuid_cliente`.

## Pruebas

- Antes de dar por terminado un caso de uso, compara el código con su diagrama de secuencia: cada `alt` y cada CA citado debe tener su rama en el código y su prueba.
- Una prueba por criterio de aceptación: `test_hu02_ca3_2_<descripcion>`. Las reglas se prueban sin HTTP.
- Toda transición no permitida por el D03 §8 tiene su prueba de 409.
- Backend con pytest-django.

## Git

- Ramas por historia. Commits convencionales que citan la historia y el criterio: `feat(pedidos): registrar pedido con ítems (HU02 CA1.1)`.
- La definición de terminado está en `docs/plan-de-trabajo/definicion-de-listo-y-terminado.md`.

## Lo que no haces sin preguntar

- Agregar una dependencia, biblioteca o versión que no esté en `docs/arquitectura/estructura/tecnologias.md`.
- Agregar estados, transiciones, tablas, columnas o rutas que no estén en el D03, D07 o D08.
- Subir secretos. La configuración va en variables de entorno (`.env.example`).

## Skills del proyecto

Procedimientos en `skills/` (un `SKILL.md` por carpeta; si tu herramienta no las carga sola, lee el archivo). Catálogo y recorrido completo: `skills/README.md`.

| Fase | Skills |
|---|---|
| Contexto | `contexto-proyecto`, `leer-contexto-modulo` |
| Planificación | `flujo-git-y-sprints` |
| Entorno | `preparar-entorno` |
| Backend | `crear-app-django`, `modelos-desde-er`, `maquina-estados`, `caso-de-uso-backend`, `eventos-auditoria-notificaciones`, `endpoint-api` |
| Frontend | `feature-angular`, `pedidos-sin-conexion` |
| Calidad | `solid-buenas-practicas-backend`, `solid-buenas-practicas-frontend`, `pruebas-desde-criterios`, `validar-contra-docs` |
| Documentación | `actualizar-docs`, `diagramas-mermaid`, `revisar-trazabilidad` |

Al empezar una sesión, usa `contexto-proyecto`. Antes de cerrar cualquier cambio en `docs/`, corre `python3 scripts/docs/validar_docs.py`.
