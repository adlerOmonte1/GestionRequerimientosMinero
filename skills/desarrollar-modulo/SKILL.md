---
name: desarrollar-modulo
description: Procedimiento maestro para construir un módulo completo. Un módulo es una carpeta de app (cuentas, catalogos, auditoria…) con todo su backend y todo su frontend, entregado en dos partes. N-B es la carpeta completa del backend, probada en Postman, y N-F son sus pantallas de Angular. Cada parte tiene pasos con puerta, se registra en docs/plan-de-trabajo/avance/ y termina con los comandos git listos para copiar. Úsala cuando el usuario diga «haz el módulo 1-B», «haz el 1-F», «sigue con el módulo», «siguiente paso», «continúa el B2», «cierra el módulo», o pida implementar los casos de uso de una app.
---

# Desarrollar un módulo

| Parte | Entradas | Salida |
|---|---|---|
| **N-B** · backend del módulo N | Número del módulo y el plan | La carpeta `backend/apps/<app>/` completa, con pruebas, su colección de Postman en verde contra Docker y su PR listo |
| **N-F** · frontend del módulo N | El N-B terminado y probado por el autor | Las pantallas del módulo funcionando contra la API real, con su PR listo |

## Meta

Entregar cada módulo completo (backend y frontend) antes de empezar el siguiente. Así el autor puede probarlo en Postman, verlo en pantalla y entender su flujo de punta a punta: modelo → repositorio → dominio → servicio → serializer → vista → ruta → pantalla. Siempre con las mismas puertas y las mismas skills, código legible desde el primer commit y el avance a la vista.

## Cuándo usarla

- Cuando el autor pide un módulo por su número y su parte: «módulo 1-B», «módulo 1-F».
- Cuando no está claro en qué paso va un módulo: se mira `docs/plan-de-trabajo/avance/README.md` y la rama actual.

## Fuentes de verdad

| Qué | Dónde |
|---|---|
| Los nueve módulos y qué casos de uso, tablas, rutas y pantallas trae cada uno; pasos y puertas | `docs/plan-de-trabajo/plan-de-desarrollo-por-modulo.md` |
| Qué se hizo, qué está en curso, commits y PR de cada módulo | `docs/plan-de-trabajo/avance/` |
| Casos de uso, RF y diagramas (por épica, carpetas M01 a M09) | `docs/modulos/Mxx-*/`; la columna «Documentación» del plan dice cuáles |
| Reglas para agentes | `AGENTS.md` y `docs/modulos/Mxx-*/AGENTS.md` |
| Definición de terminado y CG1–CG8 | `docs/plan-de-trabajo/definicion-de-listo-y-terminado.md` |
| Cómo se entregan los commits y el PR | `skills/flujo-git-y-sprints/SKILL.md` y `.github/pull_request_template.md` |

## Procedimiento

### Antes de cada vuelta

1. Lee la fila del módulo en el plan (sección 1) y su hoja en `docs/plan-de-trabajo/avance/`.
   - **Antes de empezar un módulo, confirma que los anteriores están integrados en `main`**, backend y frontend: `git fetch` y `git log origin/main..origin/<rama>` no debe mostrar nada. Si falta un backend (pasó con el del módulo 2: su frontend llegó a `main` sin su API), se integra primero.
2. Confirma la rama: `git branch --show-current`. Debe ser `feat/backend/modulo-NN-carpeta` en la parte B o `feat/frontend/modulo-NN-carpeta` en la parte F (única definición: `docs/arquitectura/estructura/convenciones.md`); si no, prepara los comandos para crearla.
3. Comprueba el entorno: `docker compose ps` con `db`, `api` y `web` arriba, y `make check` en verde **antes** de tocar nada (línea base). Si algo ya falla, avísalo y no lo mezcles con el trabajo nuevo.
4. **Verifica que las skills están conectadas** a la herramienta (en Claude Code, `.claude/skills` apunta a `skills/`; si falta, créalo y avisa antes de empezar) y **lee completo cada `SKILL.md` que cita el paso**, no solo su resumen de `AGENTS.md`. `codigo-legible` y la skill de SOLID de la capa se leen en **todos** los pasos que escriben código. Un módulo hecho sin haberlas leído se rehace.
5. Di al autor en qué paso empiezas y qué vas a entregar.

### Primera parte · N-B · Backend, hasta Postman

Se trabaja **solo en la carpeta de la app** y en lo de `common/` que esa app necesita por primera vez. Nunca se crea código de otra app por adelantado. Si se necesita algo de una app que todavía no existe, se publica como evento y esa app lo escuchará en su propio módulo.

| Paso | Skills en orden | Qué | Puerta |
|---|---|---|---|
| **B0 Preparación** | `contexto-proyecto` → `leer-contexto-modulo` (una ficha por CU) → `flujo-git-y-sprints` | Ficha del módulo: CU, criterios y su prueba, tablas, rutas, pantallas, pendientes. Rama del módulo y su hoja de avance | El autor aprueba la ficha |
| **B1 Datos** | `modelos-desde-er` + `codigo-legible` | Modelos, migraciones, datos iniciales, permisos de base | `scripts/db/comparar_con_d07.sh <tablas>` sin diferencias; `make migrate` en verde |
| **B2 Reglas** | `pruebas-desde-criterios` → `maquina-estados` → `caso-de-uso-backend` → `eventos-auditoria-notificaciones`, con `solid-buenas-practicas-backend` y `codigo-legible` | Pruebas en rojo; luego repositorios, dominio, servicios y eventos | Pruebas de todos los CA del módulo en verde |
| **B3 API** | `endpoint-api` + `codigo-legible` | Serializers, vistas, rutas, permisos, OpenAPI y la carpeta del módulo en la colección de `postman/` | Pruebas de API (éxito, 400, 403, 409) en verde; `/api/docs/` al día |
| **B4 Validación** | `codigo-legible` → `solid-buenas-practicas-backend` → `validar-contra-docs` | Revisión de toda la carpeta; recorrido de la colección de Postman contra Docker; descripción del PR del backend | Informe sin «No cumple»; `make check` en verde; Postman en verde; push y PR del backend entregados |

Al terminar B4, el autor prueba en Postman. El N-F empieza cuando él lo pide, en una rama nueva `feat/frontend/…` que sale de `main` cuando el PR del backend ya se integró.

### Segunda parte · N-F · Frontend

| Paso | Skills en orden | Qué | Puerta |
|---|---|---|---|
| **F1 Acceso a la API** | `feature-angular` + `solid-buenas-practicas-frontend` + `codigo-legible` | Interfaces desde el OpenAPI; servicios de `data-access/` | Pruebas de los servicios en verde |
| **F2 Pantallas** | `feature-angular` (+ `pedidos-sin-conexion` en el módulo 4) | `pages/` y `ui/`, más lo de `core/` y `shared/` (del frontend) que se usa por primera vez | Pruebas de componentes en verde |
| **F3 Recorrido** | `feature-angular` | Cada pantalla contra la API de Docker, con cada perfil | Sin errores a 360, 768 y 1280 px |
| **F4 Validación y cierre** | `codigo-legible` → `solid-buenas-practicas-frontend` → `validar-contra-docs` → `actualizar-docs` → `revisar-trazabilidad` → `flujo-git-y-sprints` | Revisión, documentación, trazabilidad y descripción del PR | `make check` y `make docs` en verde (incluye Prettier: `make front-format` antes si hace falta); DoD y CG1–CG8; push y PR entregados |

Un módulo sin pantallas propias hace solo el cierre de F4 después de B4.

### Al cerrar cada paso

1. Corre lo que corresponde (`make test`, `make lint`, `make front-test`, `make front-lint`, `make legibilidad`, `make docs`) y muestra el resultado. `make legibilidad` (`scripts/dev/validar_legibilidad.py`) comprueba las reglas mecánicas de `codigo-legible`: debe dar 0 problemas.
2. **Explica al autor cada archivo nuevo**: qué hace, de qué capa es y por qué está ahí, con su fragmento clave. El autor tiene que entender el código, no solo recibirlo.
3. Actualiza la hoja del módulo en `docs/plan-de-trabajo/avance/` (paso terminado, verificación, commits) y la tabla de `avance/README.md`.
4. Entrega los comandos git del paso, con el formato de `flujo-git-y-sprints`: un bloque por commit, listos para copiar, y el de la hoja de avance incluido.
5. Termina con un resumen corto: qué quedó hecho, qué se verificó, qué sigue y qué decisión espera del autor.

### Al cerrar cada parte (B4 y F4)

1. Escribe la descripción del PR en `docs/plan-de-trabajo/avance/pr/`, en un archivo con la parte y el módulo (`backend-modulo-01-cuentas.md`, `frontend-modulo-01-cuentas.md`), con la plantilla `.github/pull_request_template.md`.
2. Entrega los comandos de `git push` y de `gh pr create --body-file` con esa descripción.
3. Marca la parte como terminada en `avance/README.md` con el enlace del PR y anota lo que hereda el siguiente módulo.

## Reglas

- **Pruebas antes que código** en B2, B3, F1 y F2: se escriben, se ven fallar por la razón correcta y luego se implementa.
- **Un módulo a la vez.** No se toca otra app del backend ni otro feature, salvo `common/` y `shared/` cuando el módulo los necesita por primera vez.
- **N-F consume la API real** del módulo (Docker), no datos inventados.
- **Si un paso descubre un hueco en la documentación**, se detiene, se usa `actualizar-docs` con la decisión del autor y luego se sigue.
- **La documentación es la base, no el techo:** si aparece una forma mejor, se propone, se registra y se aplica (AGENTS.md).

## Formato del informe de paso

```markdown
## Módulo N-B · Paso Bn · <nombre> — terminado

**Hecho:** …
**Cómo funciona:** archivo por archivo, en orden de capa
**Verificado:** make test (n pruebas), lint, Postman, docs: …
**Pendiente o decisiones:** …

### Comandos para copiar
(bloques de flujo-git-y-sprints)

**Siguiente:** Bn+1 · …
```

## Lista de verificación

- [ ] Línea base en verde antes de empezar.
- [ ] Solo se tocó la carpeta del módulo (y `common/` o `shared/` cuando hacía falta).
- [ ] Se leyeron completas las skills del paso y se aplicaron en su orden (con `codigo-legible` y SOLID desde la primera línea, no al final).
- [ ] `make legibilidad` da 0 problemas y se revisó a mano lo que no puede revisar (nombres que dicen qué hacen, comentarios con el porqué, ejemplos en las fórmulas).
- [ ] La puerta del paso se cumple y se mostró su evidencia.
- [ ] Cada archivo nuevo quedó explicado al autor.
- [ ] Hoja del módulo y `avance/README.md` al día.
- [ ] Comandos git entregados para copiar.

## Skills relacionadas

`contexto-proyecto`, `leer-contexto-modulo`, `modelos-desde-er`, `pruebas-desde-criterios`, `caso-de-uso-backend`, `endpoint-api`, `feature-angular`, `codigo-legible`, `validar-contra-docs`, `actualizar-docs`, `flujo-git-y-sprints`.
