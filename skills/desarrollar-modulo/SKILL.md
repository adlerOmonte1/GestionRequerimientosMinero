---
name: desarrollar-modulo
description: Procedimiento maestro para construir un módulo completo (M01 a M09) con backend y frontend a la par, en las fases F0 a F6 del plan de desarrollo por módulo, cada una con su puerta de verificación, aplicando en cada fase las skills que corresponden y entregando al usuario los comandos git listos para copiar. Úsala cuando el usuario diga «empecemos el módulo…», «haz el M01», «sigue con el módulo», «siguiente fase», «continúa la F2», «cierra el módulo», o pida implementar varios casos de uso de un mismo módulo.
---

# Desarrollar un módulo

| Fase | Entradas | Salida |
|---|---|---|
| Construcción, un módulo a la vez | Módulo Mxx y el plan | Módulo con backend y frontend probados, en su rama, con su PR listo |

## Meta

Que cada módulo se entregue completo, con las mismas fases, las mismas puertas y las mismas skills, de modo que la calidad no dependa de recordar qué aplicar: backend y frontend del módulo juntos, código legible desde el primer commit y la documentación al día.

## Cuándo usarla

- Al empezar, continuar o cerrar un módulo.
- Cuando no está claro en qué fase va un módulo: se mira la tabla «Avance» del plan y la rama actual.

## Fuentes de verdad

| Qué | Dónde |
|---|---|
| Orden de módulos, fases, puertas y detalle de M01 | `docs/plan-de-trabajo/plan-de-desarrollo-por-modulo.md` |
| Módulo: historias, RF, casos de uso, diagramas | `docs/modulos/Mxx-*/` |
| Reglas para agentes | `AGENTS.md` y `docs/modulos/Mxx-*/AGENTS.md` |
| Definición de terminado y CG1–CG8 | `docs/plan-de-trabajo/definicion-de-listo-y-terminado.md` |
| Cómo se entregan los commits | `skills/flujo-git-y-sprints/SKILL.md` |

## Procedimiento

### Antes de cada vuelta

1. Lee la sección del módulo en el plan y su fila en «Avance».
2. Confirma la rama: `git branch --show-current`. Si no es la del módulo, prepara los comandos para crearla (F0).
3. Comprueba el entorno: `docker compose ps` con `db`, `api` y `web` arriba, y `make check` en verde **antes** de tocar nada (línea base). Si algo ya falla, se avisa y no se mezcla con el trabajo nuevo.
4. Di al usuario en qué fase empiezas y qué vas a entregar en ella.

### Las fases

Una fase por vuelta, salvo que el usuario pida más. Cada fase termina en su puerta.

| Fase | Skills en orden | Backend | Frontend | Puerta |
|---|---|---|---|---|
| **F0 Preparación** | `contexto-proyecto` → `leer-contexto-modulo` (una ficha por CU) → `flujo-git-y-sprints` | Fichas; pendientes del módulo con propuesta | Fichas de las pantallas; filas de `interfaces-frontend.md` | Ficha del módulo aprobada por el usuario |
| **F1 Datos** | `modelos-desde-er` + `codigo-legible` | Modelos, migraciones, permisos, datos iniciales | — | Esquema igual al D07; `make migrate` en verde |
| **F2 Reglas** | `pruebas-desde-criterios` → `maquina-estados` → `caso-de-uso-backend` → `eventos-auditoria-notificaciones`, con `solid-buenas-practicas-backend` y `codigo-legible` | Pruebas en rojo, luego dominio y casos de uso | — | Pruebas de todos los CA en verde |
| **F3 API** | `endpoint-api` + `codigo-legible` | Vistas, serializers, rutas, permisos, OpenAPI, Postman | — | Pruebas de API en verde; `/api/docs/` al día |
| **F4 Frontend** | `feature-angular` (+ `pedidos-sin-conexion` en M02), con `solid-buenas-practicas-frontend` y `codigo-legible` | — | `data-access/`, `pages/`, `ui/`, pruebas | Pruebas, lint y build en verde; recorrido a 360, 768 y 1280 px contra la API real |
| **F5 Validación** | `codigo-legible` → `solid-buenas-practicas-backend` → `solid-buenas-practicas-frontend` → `validar-contra-docs` | Revisión completa | Revisión completa | Informe sin «No cumple»; `make check` en verde |
| **F6 Cierre** | `actualizar-docs` → `revisar-trazabilidad` → `flujo-git-y-sprints` | Docs y trazabilidad | Docs y trazabilidad | DoD y CG1–CG8; `make docs` en 0; push y PR entregados |

### Al cerrar cada fase

1. Corre lo que corresponde a la fase (`make test`, `make lint`, `make front-test`, `make front-lint`, `make docs`) y muestra el resultado.
2. Entrega al usuario los comandos git de la fase, con el formato de `flujo-git-y-sprints` (un bloque por commit, listos para copiar).
3. Actualiza la tabla «Avance» del plan si la fase cambia el estado del módulo.
4. Termina con un resumen corto: qué quedó hecho, qué se verificó, qué sigue y qué decisión espera del usuario.

### Al cerrar el módulo (F6)

1. Comandos de `git push` y de creación del PR.
2. Fila del módulo en «Avance» con su estado y su PR.
3. Lo que el siguiente módulo hereda (por ejemplo, eventos que M07 va a escuchar).

## Reglas

- **Pruebas antes que código** en F2, F3 y F4: se escriben, se ven fallar por la razón correcta y luego se implementa.
- **Backend y frontend del mismo módulo en la misma rama.** F4 consume la API real del módulo (Docker), no datos inventados.
- **Si una fase descubre un hueco en la documentación**, se detiene la fase, se usa `actualizar-docs` con la decisión del usuario y luego se sigue.
- **La documentación es la base, no el techo:** si aparece una forma mejor, se propone, se registra y se aplica (AGENTS.md).

## Formato del informe de fase

```markdown
## Mxx · Fase Fn · <nombre> — terminada

**Hecho:** …
**Verificado:** make test (n pruebas), make front-test (n), lint, docs: …
**Pendiente o decisiones:** …

### Comandos para copiar
(bloques de flujo-git-y-sprints)

**Siguiente:** Fn+1 · …
```

## Lista de verificación

- [ ] Línea base en verde antes de empezar.
- [ ] Se aplicaron las skills de la fase, en su orden.
- [ ] La puerta de la fase se cumple y se mostró su evidencia.
- [ ] Comandos git entregados para copiar.
- [ ] Plan actualizado al cerrar el módulo.

## Skills relacionadas

Todas: esta skill las ordena. En especial `flujo-git-y-sprints` (entrega), `codigo-legible` (en cada fase con código) y `validar-contra-docs` (F5).
