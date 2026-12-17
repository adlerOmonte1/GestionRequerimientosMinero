---
name: feature-angular
description: Crea o completa una feature del frontend Angular (pedidos, atencion, despachos, mantenimiento, catalogos-usuarios, reportes-bandeja) con Angular CLI: rutas con carga diferida, guards de sesión y perfil, servicios que heredan de CrudServiceBase, interfaces desde el OpenAPI, formularios reactivos, interceptores de credenciales, errores y conexión, y pantallas fieles a los prototipos del D05 con las reglas de usabilidad (44 px, tres datos obligatorios, hora de Lima). Úsala cuando el usuario diga «crea la pantalla…», «el formulario de…», «componente», «ruta», «guard», «servicio de Angular», «interceptor», «frontend de…» o nombre una pantalla W01–W33.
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
2. **Feature:** una de las seis del D06 §8.1, con su ruta de carga diferida. Cada una tiene `data-access/` (el único lugar que habla con la API), `pages/`, `ui/` y `domain/` (mapa en `frontend/src/app/LEEME.md`). Los comandos corren en el contenedor (`docker compose run --rm --no-deps web …`):

   ```bash
   npx ng generate component features/pedidos/pages/nuevo-pedido
   npx ng generate service features/pedidos/data-access/pedidos-api
   ```

3. **Rutas:** protegidas con `sesionGuard` y `perfilGuard`. Son ayuda de navegación; el permiso real lo da la API (RNF11).
4. **Datos:** el servicio hereda de `CrudServiceBase<T>` y agrega solo las acciones POST con nombre del recurso. Las interfaces TypeScript se generan del esquema OpenAPI, no se escriben a mano (D06 §8.3).
5. **Formularios reactivos:** repiten las validaciones de formato del servidor para avisar antes (CG2), sin reemplazarlas. Las reglas de negocio solo viven en el backend.
6. **Errores:** no se manejan en cada pantalla; lo hacen los interceptores (D06 §8.2): 401 al inicio de sesión sin perder el borrador, 403 «No tiene permiso», 409 recarga y avisa, sin red «Sin conexión».
7. **Presentación:**
   - Controles táctiles de al menos 44 × 44 px y un máximo de tres datos obligatorios por ítem (RNF02).
   - Fechas en hora de Perú, formato `dd/mm/aaaa hh:mm` (CG7).
   - Chrome para Android, Safari para iPhone y escritorio (CG8, RNF14).
   - Las correcciones de la evaluación heurística del D05 §8 y §9.
8. **Pruebas** con Karma y Jasmine (B3): servicios con `HttpTestingController`, guards, interceptores y la lógica de cada componente; `npm run test:ci` con cobertura. Antes del PR: `npm run lint` y `npm run format:check`.

## Reglas

- Sin conexión solo existe para pedidos nuevos: skill `pedidos-sin-conexion`.
- Biblioteca de componentes: Angular Material 17.3 y CDK con el tema de `interfaces-frontend.md` (B2). Ninguna otra sin registrarla.
- No se muestra lo que el perfil no debe ver, aunque la API ya lo oculte (doble barrera visual, no de seguridad).
- La pantalla sigue el prototipo; un cambio de diseño pasa por `actualizar-docs`.

## Lista de verificación

- [ ] Ruta y perfil iguales a `pantallas.md`.
- [ ] Servicio sobre `CrudServiceBase<T>` con tipos del OpenAPI.
- [ ] Errores manejados por interceptores.
- [ ] 44 px, tres datos obligatorios, hora de Lima, tres navegadores.
- [ ] Comparada con el prototipo del D05.

## Skills relacionadas

- Antes: `endpoint-api`.
- Junto: `pedidos-sin-conexion` (M02).
- Después: `validar-contra-docs`.
- Siempre: `solid-buenas-practicas-frontend`.
