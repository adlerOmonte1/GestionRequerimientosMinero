---
name: feature-angular
description: Crea o completa una feature del frontend Angular (auth, catalogos, pedidos, atencion, despachos, mantenimiento, reportes-bandeja) con Angular CLI: rutas con carga diferida, guards de sesión y perfil, servicios de datos por recurso como los de la tesis, interfaces desde el OpenAPI, formularios reactivos, interceptores de credenciales, errores y conexión, y pantallas fieles a los prototipos del D05 con las reglas de usabilidad (44 px, tres datos obligatorios, hora de Lima). Úsala cuando el usuario diga «crea la pantalla…», «el formulario de…», «componente», «ruta», «guard», «servicio de Angular», «interceptor», «frontend de…» o nombre una pantalla W01–W33.
---

# Feature de Angular

| Fase | Entradas | Salida |
|---|---|---|
| Implementación, después del endpoint | Pantallas del caso de uso y su API | Rutas, componentes y servicios probados |

## Meta

Que cada pantalla sea la del prototipo, que consuma la API sin duplicar reglas de negocio y que se comporte igual ante errores y falta de conexión.

## Cuándo usarla

- Para cada pantalla del caso de uso en curso.

## Fuentes de verdad

| Qué | Dónde |
|---|---|
| Pantallas W01–W33: ruta, perfil, historia | `docs/trazabilidad/pantallas.md` |
| Componentes de página y compartidos, tema y navegación | `docs/arquitectura/diseno/interfaces-frontend.md` |
| Prototipos | `docs/expediente/img/D05/` y `docs/expediente/D05-mockups-evaluacion-heuristica.md` |
| Guía visual y hallazgos de usabilidad | D05 §6, §8 y §9 |
| Features, carpetas y rutas | `docs/arquitectura/estructura/estructura-monorepo.md` §Frontend (D06 §8.1) |
| Guards e interceptores | D06 §8.2 en `docs/expediente/D06-documento-arquitectura.md` |
| Convenciones del frontend | `docs/arquitectura/estructura/convenciones.md` §Frontend |
| Lo que muestra cada respuesta | `docs/modulos/Mxx-*/diagramas/secuencia/CU-xx.y-*.md` |
| Criterios generales | CG2, CG7 y CG8 en `docs/plan-de-trabajo/definicion-de-listo-y-terminado.md` |

## Procedimiento

1. **Ubica la pantalla** en `pantallas.md` (ID, ruta, perfil), abre su prototipo y su fila en `interfaces-frontend.md` §6 (componente de página y compartidos).
2. **Feature:** una de las de `frontend/src/app/LEEME.md` (`auth`, `catalogos`, `pedidos`, `atencion`, `despachos`, `mantenimiento`, `reportes-bandeja`, ADR-21), con su ruta de carga diferida. Se escribe como la feature equivalente del frontend de la tesis LogisticaMinera (`features/auth` es el modelo): `data-access/` (el único lugar que habla con la API), `pages/` (una `…Page` por pantalla, que coordina), `ui/` (componentes presentacionales y diálogos) y `reglas/` solo si hace falta. Los comandos corren en el contenedor (`docker compose run --rm --no-deps web …`):

   ```bash
   npx ng generate component features/pedidos/pages/nuevo-pedido
   npx ng generate service features/pedidos/data-access/pedidos-api
   ```

3. **Rutas:** dentro de `rutas-con-sesion.routes.ts`, con `permisoGuard('PERMISO')` de la matriz `core/autorizacion/permisos.ts`; la entrada del menú va en `core/layout/navegacion.ts` y sale de `rutas-pendientes.ts`. Son ayuda de navegación; el permiso real lo da la API (RNF11).
4. **Datos:** un servicio por recurso en `data-access/`, como `ConsultaApiService` de la tesis: `HttpClient`, la dirección con nombre (`urlDeCatalogos`) y `crearParametros`; las acciones con nombre van por POST. Cada método dice verbo y recurso (`listarValoresDelCatalogo`, `restablecerClaveDelUsuario`), nunca `listar()` solo, con su comentario cuando hay un criterio que cuidar (ejemplo completo en la Regla 3 de `codigo-legible`). Los tipos van en `models/` (PENDIENTE: P-04, generarlos del OpenAPI). La página trae datos con `crearListadoPaginado`, `crearPedidoAlServidor` o `EnvioFormulario` (`shared/`).
5. **Formularios reactivos:** repiten las validaciones de formato del servidor para avisar antes (CG2), sin reemplazarlas. Las reglas de negocio solo viven en el backend.
6. **Errores:** el interceptor de `core/errores/` traduce todo a `ErrorApi` y resuelve el 401, el 403, la red y el 5xx (D06 §8.2). El 400, el 404 y el 409 los muestra la pantalla: `app-aviso-error` sobre el formulario y `aplicarErrorEnFormulario` en cada campo; en una lista, `NotificacionService.mostrarRechazo`.
7. **Presentación:**
   - Fiel al prototipo del D05 y **sin estilos propios**: la página y sus `ui/` no tienen `.scss`; se arman con las piezas de `src/styles/componentes/`. Si falta una, se agrega a la base con su ejemplo (Regla 7 de `codigo-legible` y `references/sistema-visual.md`).
   - Controles táctiles de al menos 44 × 44 px y un máximo de tres datos obligatorios por ítem (RNF02).
   - Fechas en hora de Perú, formato `dd/mm/aaaa hh:mm` (CG7).
   - Chrome para Android, Safari para iPhone y escritorio (CG8, RNF14).
   - Las correcciones de la evaluación heurística del D05 §8 y §9.
8. **Pruebas** con Karma y Jasmine (B3), con las fábricas de `testing/fabricas.ts`: servicios con `HttpTestingController`, guards, interceptores y la lógica de cada página y componente; `npm run test:ci` con cobertura. Antes del PR: `npm run lint` y `npm run format:check`.

## Reglas

- Sin conexión solo existe para pedidos nuevos: skill `pedidos-sin-conexion`.
- Biblioteca de componentes: Angular Material 17.3 y CDK con el sistema de estilos de `src/styles/` (el de la tesis, ADR-21). Ninguna otra sin registrarla. Antes de crear una pieza, busca en `shared/`: casi todo lo de una lista o un formulario ya existe.
- No se muestra lo que el perfil no debe ver, aunque la API ya lo oculte (doble barrera visual, no de seguridad).
- La pantalla sigue el prototipo; un cambio de diseño pasa por `actualizar-docs`.

## Lista de verificación

- [ ] Ruta y perfil iguales a `pantallas.md`.
- [ ] Servicio de `data-access/` con sus tipos en `models/`, escrito como el de la tesis.
- [ ] Errores manejados por interceptores.
- [ ] 44 px, tres datos obligatorios, hora de Lima, tres navegadores.
- [ ] Comparada con el prototipo del D05.
- [ ] Sin `.scss` en la feature; `make legibilidad` (con `validar_estilos.py`) en 0.

## Skills relacionadas

- Antes: `endpoint-api`.
- Junto: `pedidos-sin-conexion` (M02).
- Después: `validar-contra-docs`.
- Siempre: `solid-buenas-practicas-frontend`.
