---
name: pedidos-sin-conexion
description: Implementa el registro de pedidos sin señal en la unidad minera (RF08, RNF06, ADR-05): borradores en IndexedDB con uuid_cliente fijo, envío automático con Background Sync o al reabrir la app, CSRF desde el service worker, respuesta idempotente del servidor (201 la primera vez, 200 con el mismo pedido después), compresión de fotos a 1 MB y manejo de 401 y 400 sin perder el borrador. Úsala cuando el usuario diga «sin conexión», «offline», «borrador», «IndexedDB», «service worker», «Background Sync», «uuid_cliente», «se duplicó un pedido» o trabaje en CU-02.3.
---

# Pedidos sin conexión

| Fase | Entradas | Salida |
|---|---|---|
| Sprint 2 (CU-02.3) | Registro de pedidos en línea ya funcionando (CU-02.1) | Borradores que llegan una sola vez al servidor |

## Meta

Que un pedido hecho sin señal no se pierda ni se duplique, pase lo que pase con la conexión, la app o la sesión.

## Cuándo usarla

- Al implementar CU-02.3 y al tocar `offline/` o el service worker.

## Cuándo no usarla

- Para cualquier otra operación: atender, despachar, recibir o anular **requieren conexión** (D06 §11.1).

## Fuentes de verdad

| Qué | Dónde |
|---|---|
| Reglas del envío sin conexión | `docs/arquitectura/diseno/sin-conexion-y-notificaciones.md` (D06 §11) |
| Criterios | `docs/modulos/M02-registro-pedidos/casos-de-uso/CU-02.3-guardar-borradores-sin-conexion-y-enviarlos-sin-du.md` |
| Secuencia | `docs/modulos/M02-registro-pedidos/diagramas/secuencia/CU-02.3-guardar-borradores-sin-conexion-y-enviarlos-sin-du.md` |
| Decisión | ADR-05 y ADR-16 en `docs/arquitectura/adr/` |
| Restricción única | `pedido.uuid_cliente` en `docs/diagramas/entidad-relacion.md` |

## Procedimiento

1. **Frontend, `offline/`:**
   - `BorradoresService`: guarda, lista, edita y descarta borradores en IndexedDB (con la biblioteca `idb` 8, la misma de la tesis) con `uuid_cliente` generado al crear el borrador y fecha y hora del dispositivo (CA3.1, CA3.4).
   - `SincronizacionService`: envía cada borrador pendiente con el **mismo** `uuid_cliente` en todos los reintentos.
   - Disparo: Background Sync; sin él (Safari en iPhone), al abrir la app o con el evento `online` (CA3.2).
   - Antes del POST desde el service worker: `GET /api/v1/sesion/csrf/` y luego `POST /api/v1/pedidos/` con la cookie de sesión.
   - Respuestas: 200 o 201 → borra el borrador y muestra el código PED (CA3.6); 401 → conserva y pide iniciar sesión; 400 → lo marca para corregir.
   - Los borradores sobreviven a cierre, reinicio y sesión vencida (CA3.5).
   - Fotos comprimidas en el navegador a 1 MB como máximo (CU-02.1 CA1.5, ADR-16).
2. **Backend, `RegistrarPedido`:**
   - Busca por `uuid_cliente` antes de crear: si existe, responde 200 con ese pedido; si no, crea y responde 201 (CA3.3, RNF06).
   - La restricción única en la base es la última barrera ante dos envíos simultáneos.
3. **Pruebas:**
   - Backend: dos POST con el mismo `uuid_cliente` dan un solo pedido; dos simultáneos, también.
   - Frontend: borrador sin red, envío al volver, 401, 400 y conservación tras recargar.
   - Manual en un teléfono real en modo avión, Android y iPhone (CG8).

## Reglas

- IndexedDB guarda solo borradores, nunca copias de datos del servidor (D06 §8.4). Excepción: el service worker conserva las listas de unidades, frentes y categorías (ADR-22).
- El service worker no lee cookies: el token CSRF viene en el cuerpo de `GET /api/v1/sesion/csrf/`. Antes de enviar un borrador, comprueba con `GET /api/v1/sesion/actual/` que la sesión es del mismo usuario que lo creó.
- El `uuid_cliente` no cambia jamás después de creado.
- El borrador se borra solo con 200 o 201.

## Lista de verificación

- [ ] CA3.1 a CA3.6 con pruebas en verde.
- [ ] Idempotencia probada con envíos repetidos y simultáneos.
- [ ] Probado en Android e iPhone sin señal.

## Skills relacionadas

- `feature-angular`, `caso-de-uso-backend`, `pruebas-desde-criterios`.
- Siempre: `solid-buenas-practicas-frontend`.
