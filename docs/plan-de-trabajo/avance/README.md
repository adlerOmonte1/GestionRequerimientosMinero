# Avance del desarrollo

Qué se hizo, qué está en curso y qué sigue, módulo por módulo. Un módulo es una carpeta de app con todo su backend y todo su frontend, construido en dos partes: **N-B** (backend, hasta Postman) y **N-F** (frontend). Qué trae cada módulo y cómo se construye: [plan de desarrollo por módulo](../plan-de-desarrollo-por-modulo.md).

**Última actualización:** 22/12/2026 · **Terminados:** módulos 1 a 9 (backend y frontend), verificados en Docker. Los módulos 1 a 4 están en `main`; del 5 falta fusionar su PR de frontend y los módulos 6 a 9 esperan sus commits y PR. Sigue el despliegue (HT03) y las pruebas con usuarios.

## 1. Estado general

| N.º | Módulo | Parte B · Backend | Parte F · Frontend | PR backend | PR frontend | Hoja |
|---|---|---|---|---|---|---|
| — | HT01 Entorno y estándares (rama `ht01-entorno-y-estandares`) | Terminado (17/12/2026) | — | Por abrir | — | — |
| 1 | `cuentas` | ✅ | ✅ | En `main` | En `main` | [modulo-01-cuentas.md](modulo-01-cuentas.md) |
| 2 | `catalogos` | ✅ | ✅ | En `main` | En `main` | [modulo-02-catalogos.md](modulo-02-catalogos.md) |
| 3 | `auditoria` | ✅ | ✅ | En `main` | En `main` | [modulo-03-auditoria.md](modulo-03-auditoria.md) |
| 4 | `pedidos` | ✅ | ✅ | En `main` | En `main` | [modulo-04-pedidos.md](modulo-04-pedidos.md) |
| 5 | `atencion` | ✅ | ✅ | En `main` | [descripción](pr/frontend-modulo-05-atencion.md) | [modulo-05-atencion.md](modulo-05-atencion.md) |
| 6 | `notificaciones` | ✅ | ✅ | [descripción](pr/backend-modulo-06-notificaciones.md) | [descripción](pr/frontend-modulo-06-notificaciones.md) | [modulo-06-notificaciones.md](modulo-06-notificaciones.md) |
| 7 | `mantenimiento` | ✅ | ✅ | [descripción](pr/backend-modulo-07-mantenimiento.md) | [descripción](pr/frontend-modulo-07-mantenimiento.md) | [modulo-07-mantenimiento.md](modulo-07-mantenimiento.md) |
| 8 | `despachos` | ✅ | ✅ | [descripción](pr/backend-modulo-08-despachos.md) | [descripción](pr/frontend-modulo-08-despachos.md) | [modulo-08-despachos.md](modulo-08-despachos.md) |
| 9 | `reportes` | ✅ | ✅ | [descripción](pr/backend-modulo-09-reportes.md) | [descripción](pr/frontend-modulo-09-reportes.md) | [modulo-09-reportes.md](modulo-09-reportes.md) |

Leyenda: ⚪ sin empezar · 🟡 en curso · ✅ terminado.

## 2. Backlog de construcción

Lista de trabajo por módulo y parte, en orden. El backlog del producto (épicas, historias y puntos) sigue siendo el del D04 en [epicas-y-backlog.md](../epicas-y-backlog.md); este backlog dice **en qué orden se construye**.

| Unidad | Qué se entrega | Casos de uso | Estado |
|---|---|---|---|
| **1-B** | `backend/apps/cuentas/` completa y `core/` base; Postman «01 · cuentas» | CU-01.1, CU-01.2, CU-01.3 | ✅ |
| **1-F** | Armazón, sesión, guards e interceptores; W01, cambio de clave, W29 | CU-01.1, CU-01.2, CU-01.3 | ✅ Recorrido en Docker (21/12/2026) |
| **2-B** | `backend/apps/catalogos/` completa; Postman «02 · Catálogos», «02 · Parámetros», «02 · Vehículos» | CU-01.4, CU-01.5 (CA5.3), CU-01.6, CU-05.1, CU-07.5 | ✅ Verificada en Docker con Newman (21/12/2026) |
| **2-F** | W30 Catálogos, W31 Parámetros | CU-01.4, CU-01.6 | ✅ Recorrida en Docker (21/12/2026). [PR](pr/frontend-modulo-02-catalogos.md) |
| **3-B** | `backend/apps/auditoria/` completa; audita lo que publican 1 y 2; Postman «03 · Auditoría» | CU-09.1, CU-09.4 | ✅ Verificada en Docker (21/12/2026). [Hoja](modulo-03-auditoria.md) · [PR](pr/backend-modulo-03-auditoria.md) |
| **3-F** | W28 Auditoría | CU-09.4 | ✅ Recorrida en Docker (21/12/2026). [PR](pr/frontend-modulo-03-auditoria.md) |
| **4-B** | `backend/apps/pedidos/` completa; Postman «04 · Pedidos» | CU-02.1 a CU-02.8, CU-01.5 (CA5.1, CA5.2), CU-09.2 | ✅ Verificada en Docker (21/12/2026). [Hoja](modulo-04-pedidos.md) · [PR](pr/backend-modulo-04-pedidos.md) |
| **4-F** | W02, W05 a W08, W32, W33; borradores sin conexión | CU-02.1 a CU-02.8 | ✅ Recorrida en Docker (21/12/2026). [PR](pr/frontend-modulo-04-pedidos.md) |
| **5-B** | `backend/apps/atencion/` completa; Postman «05 · Atención» | CU-03.1, CU-03.2, CU-04.1 a CU-04.8 | ✅ Verificada en Docker (21/12/2026). [Hoja](modulo-05-atencion.md) · [PR](pr/backend-modulo-05-atencion.md) |
| **5-F** | W03, W09 a W14 | Ídem | ✅ Recorrida en Docker (21/12/2026). [PR](pr/frontend-modulo-05-atencion.md) |
| **6-B** | `backend/apps/notificaciones/` completa; Postman «06 · Notificaciones» | CU-08.1 a CU-08.3 | ✅ Verificada en Docker (22/12/2026). [Hoja](modulo-06-notificaciones.md) · [PR](pr/backend-modulo-06-notificaciones.md) |
| **6-F** | W25 y notificaciones push | Ídem | ✅ Recorrida en Docker (22/12/2026). [Hoja](modulo-06-notificaciones.md) · [PR](pr/frontend-modulo-06-notificaciones.md) |
| **7-B** | `backend/apps/mantenimiento/` completa; Postman «07 · Mantenimiento» | CU-07.1 a CU-07.3, CU-07.5 (CA5.2), CU-07.6 a CU-07.8, CU-09.2 | ✅ Verificada en Docker (22/12/2026). [Hoja](modulo-07-mantenimiento.md) · [PR](pr/backend-modulo-07-mantenimiento.md) |
| **7-F** | W22 a W24 | Ídem | ✅ Recorrida en Docker (22/12/2026). [Hoja](modulo-07-mantenimiento.md) · [PR](pr/frontend-modulo-07-mantenimiento.md) |
| **8-B** | `backend/apps/despachos/` completa; Postman «08 · Despachos» | CU-05.1 (CA1.4), CU-05.2 a CU-05.5, CU-06.1 a CU-06.3, CU-07.4 | ✅ Verificada en Docker (22/12/2026). [Hoja](modulo-08-despachos.md) · [PR](pr/backend-modulo-08-despachos.md) |
| **8-F** | W15 a W21 | Ídem | ✅ Recorrida en Docker (22/12/2026). [Hoja](modulo-08-despachos.md) · [PR](pr/frontend-modulo-08-despachos.md) |
| **9-B** | `backend/apps/reportes/` completa; Postman «09 · Reportes» | CU-10.1 a CU-10.3, CU-09.3 | ✅ Verificada en Docker (22/12/2026). [Hoja](modulo-09-reportes.md) · [PR](pr/backend-modulo-09-reportes.md) |
| **9-F** | W04, W26, W27 | Ídem | ✅ Recorrida en Docker (22/12/2026). [Hoja](modulo-09-reportes.md) · [PR](pr/frontend-modulo-09-reportes.md) |

Cada unidad B pasa por B0 a B4 y cada unidad F por F1 a F4 (plan, sección 2).

## 3. Cómo se registra el avance

- **Una hoja por módulo** (`modulo-NN-carpeta.md`), creada en su B0, con dos secciones: parte B y parte F. Cada paso anota qué se hizo, cómo se verificó y sus commits.
- **Este README** se actualiza al cerrar cada paso: la fila del módulo, el backlog y la línea «En curso».
- **El tablero de GitHub** ([Project](https://github.com/users/adlerOmonte1/projects/3)) tiene las mismas unidades como issues: un módulo, su parte B y su parte F. El Project es el tablero; esta carpeta es el detalle.
- **La descripción de cada PR** va en `pr/backend-modulo-NN-carpeta.md` y `pr/frontend-modulo-NN-carpeta.md`, con la plantilla [.github/pull_request_template.md](../../../.github/pull_request_template.md), y se usa con `gh pr create --body-file`.

## 4. Convenciones de Git

| Qué | Convención | Ejemplo |
|---|---|---|
| Rama | Dos por módulo, una por parte, desde `main`; formato en [convenciones](../../arquitectura/estructura/convenciones.md#nombre-de-las-ramas) | `feat/backend/modulo-01-cuentas` y `feat/frontend/modulo-01-cuentas` |
| Commit | Convencional, en español, con el alcance de la app y la historia o criterio | `feat(cuentas): bloquear al quinto intento fallido (HU01 CA1.3)` |
| Tipos | `feat` funcionalidad · `fix` corrección · `test` pruebas · `refactor` · `docs` · `chore` herramientas | `test(cuentas): pruebas de los criterios de CU-01.1` |
| Tamaño | Un commit por paso como mínimo; varios si el paso tiene partes que se entienden solas | B2: uno para `core/`, otro para los casos de uso |
| PR | Uno por rama: el del backend al cerrar B4 y el del frontend al cerrar F4 | `Módulo 1 · cuentas · backend: sesión, usuarios y contraseña` |
| Autoría | Solo el autor: sin `Co-Authored-By` ni mención a Claude o a otra herramienta de IA, en commits y PR | `git commit -m "feat(cuentas): …"` |
| Quién ejecuta | El agente prepara los comandos; el autor los ejecuta (skill `flujo-git-y-sprints`) | — |

Nunca `git add .`, nunca secretos (`.env`), nunca `push --force` a `main`.
