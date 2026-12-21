# AGENTS.md

Instrucciones para cualquier agente de IA (formato abierto [AGENTS.md](https://agents.md): lo leen Codex, Cursor, Copilot, Gemini y otros). Claude Code lo carga a través de `CLAUDE.md`, que solo contiene `@AGENTS.md`. Cada módulo tiene además su propio `AGENTS.md` en `docs/modulos/Mxx-*/`.

Sistema web de pedidos y despachos entre la unidad minera y la oficina de CONSMIN. Monorepositorio con `backend/` (Django 5.2 LTS + DRF, Python 3.12, PostgreSQL 16), `frontend/` (Angular 17 PWA con Material, Node 20) y `docs/`. Todo corre en Docker: `db`, `api` y `web`.

## Cómo se trabaja aquí, en cinco líneas

1. **La documentación de `docs/` manda.** Se programa solo lo documentado; lo que falta se pregunta.
2. **Módulo por módulo, cada uno completo.** Un módulo es una carpeta de app (`cuentas`, `catalogos`…): primero su backend entero, probado en Postman (**N-B**), y después su frontend (**N-F**). Plan: `docs/plan-de-trabajo/plan-de-desarrollo-por-modulo.md`; avance: `docs/plan-de-trabajo/avance/`; skill `desarrollar-modulo`.
3. **Pruebas antes que código**: una por criterio de aceptación.
4. **Código legible desde el primer commit**: skill `codigo-legible`, siempre junto con las de SOLID.
5. **El agente hace el trabajo y entrega los comandos git para copiar**; el autor los ejecuta (skill `flujo-git-y-sprints`).

## Regla de oro

La documentación de `docs/` es la fuente de verdad. Programa solo lo que está documentado. Si algo falta, es ambiguo o se contradice:

1. Detente y no inventes.
2. Busca en `docs/pendientes.md`. Si está ahí, usa la propuesta del documento y marca el código con `# PENDIENTE: <referencia>` (o `// PENDIENTE:` en TypeScript).
3. Si no está, agrégalo a `docs/pendientes.md` y pregunta al usuario.

Corrige primero la documentación y después el código, nunca al revés. No cambies un criterio de aceptación para que una prueba pase.

**La documentación es la base, no el techo.** Lo documentado se construye bien y completo. Si aparece una forma mejor (optimización, refactorización, deuda técnica, un requerimiento nuevo), se aplica: primero se propone al usuario, se registra en `docs/` (o en un ADR) y después se cambia el código. Nunca se mejora en silencio, y nunca se mantiene una solución peor solo porque ya estaba escrita.

## Skills: cuál usar en cada situación

Procedimientos en `skills/` (un `SKILL.md` por carpeta). Claude Code los carga por `.claude/skills`, un enlace a `skills/`; si tu herramienta no los carga sola, lee el archivo completo antes de escribir código. Catálogo y recorrido: `skills/README.md`.

| Situación | Skill |
|---|---|
| Empezar cualquier sesión; no sé qué toca | `contexto-proyecto` |
| Empezar, continuar o cerrar un módulo (M01 a M09) | `desarrollar-modulo` |
| Juntar todo lo documentado de un caso de uso antes de programar | `leer-contexto-modulo` |
| Rama, commits, push, PR, issues, sprint | `flujo-git-y-sprints` |
| Entorno, Docker, versiones, CI | `preparar-entorno` |
| Revisar o crear una app de Django | `crear-app-django` |
| Modelos y migraciones iguales al D07 | `modelos-desde-er` |
| Transiciones de estado y estado calculado del pedido | `maquina-estados` |
| Una operación que escribe datos | `caso-de-uso-backend` |
| Auditoría, notificaciones, push, cron | `eventos-auditoria-notificaciones` |
| Una ruta de la API | `endpoint-api` |
| Una pantalla de Angular | `feature-angular` |
| Pedidos sin conexión (CU-02.3) | `pedidos-sin-conexion` |
| **Escribir o revisar cualquier código** | `codigo-legible` (siempre) |
| SOLID, patrones y convenciones del backend | `solid-buenas-practicas-backend` |
| SOLID, patrones y convenciones del frontend | `solid-buenas-practicas-frontend` |
| Escribir pruebas | `pruebas-desde-criterios` |
| ¿El código cumple la documentación? | `validar-contra-docs` |
| Cambiar un requerimiento, una decisión o una versión | `actualizar-docs` |
| Escribir o corregir un diagrama | `diagramas-mermaid` |
| ¿La documentación es coherente de punta a punta? | `revisar-trazabilidad` |

Skills que se aplican juntas siempre que hay código: `codigo-legible` + `solid-buenas-practicas-backend` (en `backend/`) o `solid-buenas-practicas-frontend` (en `frontend/`).

## Cómo se construye un módulo

Un módulo es una carpeta de app con todo su backend y todo su frontend. El autor lo pide por partes: «haz el módulo 1-B» y, cuando está probado en Postman, «haz el módulo 1-F».

| Parte | Paso | Qué | Skills |
|---|---|---|---|
| **N-B** | B0 Preparación | Ficha del módulo, rama de la parte B, hoja de avance | `contexto-proyecto`, `leer-contexto-modulo`, `flujo-git-y-sprints` |
| | B1 Datos | Modelos, migraciones, permisos; esquema igual al D07 | `modelos-desde-er` |
| | B2 Reglas | Pruebas primero, estados, casos de uso, eventos | `pruebas-desde-criterios`, `maquina-estados`, `caso-de-uso-backend`, `eventos-auditoria-notificaciones` |
| | B3 API | Serializers, vistas, rutas, OpenAPI, colección de Postman | `endpoint-api` |
| | B4 Validación | Legibilidad, SOLID, cumplimiento; Postman en verde; push y PR del backend | `codigo-legible`, `solid-buenas-practicas-backend`, `validar-contra-docs` |
| **N-F** | F1 Acceso a la API | `data-access/` e interfaces | `feature-angular` |
| | F2 Pantallas | `pages/`, `ui/` y sus pruebas | `feature-angular`, `pedidos-sin-conexion` |
| | F3 Recorrido | Pantallas contra la API real a 360, 768 y 1280 px | `feature-angular` |
| | F4 Validación y cierre | Revisión, docs, trazabilidad, push y PR | `codigo-legible`, `solid-buenas-practicas-frontend`, `validar-contra-docs`, `actualizar-docs`, `revisar-trazabilidad`, `flujo-git-y-sprints` |

Un módulo a la vez: no se escribe código de otra app por adelantado (lo que falta se publica como evento). Cada paso termina con su puerta, la explicación de cada archivo nuevo, la hoja de avance al día y los comandos git para copiar.

## Mapa

| Necesito | Dónde |
|---|---|
| Los nueve módulos, sus partes B y F y sus pasos | `docs/plan-de-trabajo/plan-de-desarrollo-por-modulo.md` |
| Qué se hizo, qué está en curso, commits y PR | `docs/plan-de-trabajo/avance/README.md` |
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
| Qué hay en cada carpeta del frontend | `frontend/src/app/LEEME.md` |
| Qué hay en cada app del backend | `backend/apps/<app>/README.md` |
| Cómo crear el entorno, con todos los comandos | `docs/arquitectura/infraestructura/guia-entorno-desarrollo.md` |
| Tecnologías y versiones permitidas | `docs/arquitectura/estructura/tecnologias.md` |
| Fechas de referencia | `docs/plan-de-trabajo/sprints.md` |
| Cita exacta del expediente | `docs/expediente/D0x-*.md` |

## Arquitectura en corto

- Monolito modular. Backend en capas: `views → services → repositories → models`, al estilo del sistema de la tesis minera (ADR-20). Los servicios son funciones agrupadas por tema que reciben el objeto ya resuelto por la vista; las validaciones de formato van en `services/validadores.py`. Los repositorios solo leen. Cada capa llama solo a la de abajo. Las vistas no tienen reglas de negocio ni cambian el campo `estado`.
- Apps: `cuentas`, `catalogos`, `pedidos`, `atencion`, `despachos`, `mantenimiento`, `notificaciones`, `auditoria`, `reportes`, más `common` (lo transversal); cada una se llena al llegar su módulo. Las dependencias entre apps son las del D08 §4.1 y las comprueba `backend/common/tests/test_dependencias_entre_apps.py`.
- Cada app tiene carpetas por capa: `migrations/ models/ repositories/ services/ serializers/ views/ tests/` y `apps.py filters.py permissions.py urls.py README.md`. Modelos con `verbose_name` y constantes de opciones; permisos con una clase por operación en `common/permisos.py`; pruebas con factory-boy y los clientes `api` y `api_como`.
- Frontend con la estructura del frontend de la tesis minera (ADR-21): `core/` por responsabilidad (autorizacion, errores, guards, http, layout, sesion…), `models/` con los tipos de la API, `shared/` (components, dialogos, formularios, listados, pipes, utils) y features con `data-access/ pages/ ui/` (y `reglas/` si hace falta): `auth`, `catalogos`, `pedidos`, `atencion`, `despachos`, `mantenimiento`, `reportes-bandeja`. Un feature no importa de otro; solo `data-access/` habla con la API (lo comprueba ESLint).
- Patrones (D06 §7.2, D08 §3.2): Observer (eventos → auditoría y notificaciones), State (máquinas de estado), Strategy (7 decisiones de atención), Factory (códigos PED/DES/MAN-AAAA-NNNNN), Repository, Service Layer (servicios como funciones por tema, ADR-19). SOLID en todo.
- Cada caso de uso corre en `transaction.atomic()`, audita en la misma transacción y envía el push en `transaction.on_commit()`.
- Concurrencia optimista con `version` (409 `ConflictoVersion`). Baja lógica, sin `DELETE` (RN19).
- API: `/api/v1/`, rutas en español y plural, cambios de estado como `POST` con nombre, paginación de 20, mensajes de error en español.
- Base: esquema `pedidos`, `search_path=pedidos,public`; la API se conecta como `pedidos_app` y las migraciones como `pedidos_propietario`; usuarios propios en `pedidos.usuario` y `pedidos.rol`, con los campos del sistema de ingresos de mineral (ADR-18). El sistema es independiente: no lee ni escribe tablas de otro sistema. Sin correo.
- Frontend: features con carga diferida, servicios de datos por recurso, menú y guards que salen de la matriz de permisos (solo ayuda de navegación), interceptores de credenciales, errores y tiempo de espera, y el sistema de estilos de la tesis en `src/styles/`. Sin conexión solo se guardan borradores de pedidos con `uuid_cliente`.

## Código legible (resumen de `codigo-legible`)

- Nombres que dicen exactamente qué hacen; nunca `cargar`, `datos`, `procesar`, `aux` ni letras sueltas.
- Cada clase en el mismo orden, con comentarios numerados por bloque.
- Fórmulas como receta: un paso por línea y un ejemplo de valores; sin `reduce`, `flatMap`, comprensiones ni ternarios anidados.
- Ni las plantillas ni las vistas de DRF calculan. Cada componente en `.ts` y `.html`; las pantallas no tienen `.scss`: usan las piezas de `src/styles/componentes/` (ADR-21).
- Lo que se repite va a `common/` (backend) o `shared/` (frontend) en el mismo cambio.
- Funciones de ~30 líneas y complejidad 10 como máximo (lo avisan ruff y ESLint); un proceso lineal como el inicio de sesión puede ser una función larga con pasos numerados (ADR-19).
- `make legibilidad` comprueba lo mecánico (nombres vagos, cálculos en plantillas, vistas de más de 5 líneas, criterio como docstring en cada prueba). Lo demás se revisa leyendo la skill completa antes de escribir.

## Pruebas

- Pruebas primero, en rojo, y después el código.
- Una prueba por criterio de aceptación: `test_hu02_ca3_2_<descripcion>` en el backend, `it('… (HU02 CA3.2)')` en el frontend. Las reglas se prueban sin HTTP.
- Compara el código con el diagrama de secuencia del caso de uso: cada `alt` y cada CA citado tiene su rama en el código y su prueba.
- Toda transición no permitida por el D03 §8 tiene su prueba de 409.
- `make check` corre todo: ruff, pytest, ESLint, Prettier, Karma y el validador de documentación.

## Git

- El agente prepara y el autor ejecuta. Al cerrar cada fase, el agente entrega bloques listos para copiar: rama (la primera vez), un `git add` con rutas exactas y un `git commit` por cada commit, y al final `git push` y el PR. Formato en `flujo-git-y-sprints`.
- Dos ramas por módulo, una por parte: `feat/backend/modulo-01-cuentas` y `feat/frontend/modulo-01-cuentas`. El formato de todas las ramas está en `docs/arquitectura/estructura/convenciones.md` (única definición). Un PR por rama, con su descripción en `docs/plan-de-trabajo/avance/pr/`.
- Los commits no llevan `Co-Authored-By` ni mención a Claude ni a otra IA: un solo `-m` con el mensaje convencional, firmado solo por el autor. Lo mismo vale para las descripciones de PR.
- Commits convencionales que citan la historia y el criterio: `feat(cuentas): iniciar sesión según el perfil (HU01 CA1.1)`.
- Nunca `git add .`, nunca secretos (`.env`), nunca `push --force` a `main`.
- La definición de terminado está en `docs/plan-de-trabajo/definicion-de-listo-y-terminado.md`.

## Lo que no haces sin preguntar

- Agregar una dependencia, biblioteca o versión que no esté en `docs/arquitectura/estructura/tecnologias.md`.
- Agregar estados, transiciones, tablas, columnas o rutas que no estén en el D03, D07 o D08.
- Ejecutar `git commit`, `git push`, crear PR o issues.
- Subir secretos. La configuración va en variables de entorno (`.env.example`).

## Comandos de cada día

```bash
make up            # levanta db, api y web
make check         # todo lo que corre el CI
make migrate       # migraciones con el rol propietario y permisos
make logs          # registros de api y web
make docs          # validador de documentación y trazabilidad
```

Antes de cerrar cualquier cambio en `docs/`, corre `python3 scripts/docs/validar_docs.py`.
