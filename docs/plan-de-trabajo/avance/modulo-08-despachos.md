# Módulo 8 · `despachos`

| Campo | Valor |
|---|---|
| Carpeta del backend | `backend/apps/despachos/` y los vehículos en `backend/apps/catalogos/` |
| Frontend | `frontend/src/app/features/despachos/` |
| Casos de uso | CU-05.1 (CA1.4), CU-05.2 a CU-05.5, CU-06.1 a CU-06.3 y CU-07.4 |
| Pantallas | W15 a W21 |
| Ramas | `feat/backend/modulo-08-despachos` (parte B) y `feat/frontend/modulo-08-despachos` (parte F) |
| Estado | ✅ Partes B y F verificadas en Docker (22/12/2026) |

## Parte B · Backend

| Paso | Estado | Fecha |
|---|---|---|
| B0 · Preparación | ✅ Sin ficha aparte: se construyó de corrido | 22/12/2026 |
| B1 · Datos | ✅ `despacho` y `despacho_detalle` | 22/12/2026 |
| B2 · Reglas | ✅ Registro, salida, anulación, recepción, reposición y estados (D03 §8.4) | 22/12/2026 |
| B3 · API y Postman | ✅ Carpeta «08 · despachos» (65 solicitudes) | 22/12/2026 |
| B4 · Validación | ✅ Pruebas, ruff, legibilidad y Newman en verde | 22/12/2026 |

Las pruebas de las reglas se escribieron antes del código; las de la API, después.

### Rutas (`/api/v1/`)

| Ruta | Qué hace |
|---|---|
| `GET/POST /despachos/`, `GET /despachos/{codigo}/` | Lista, registro y detalle |
| `POST /despachos/{codigo}/confirmar-salida/`, `…/anular/` | Ajustar la salida o anular (RF54) |
| `GET /despachos/{codigo}/guia/` | Los datos de la guía, que la aplicación imprime en A4 |
| `POST /despachos/{codigo}/recepcion/` | Confirmar lo recibido y pedir reposición |
| `GET /vehiculos/{id}/historial/` | Los viajes de un vehículo |

### Cómo funciona, por capas

| Archivo | Qué hace |
|---|---|
| `services/registro.py`, `salida.py`, `anulacion.py` | El ciclo del despacho; dividir la línea si sale menos (RN23) |
| `services/recepcion.py`, `reposicion.py` | Recibir línea por línea; faltantes (RN24) y reposición (RN12) |
| `services/estados.py`, `validadores.py`, `eventos.py`, `consultas.py` | Estados, mensajes de cada criterio, auditoría y avisos |

### Lo que cambió en módulos anteriores

| Cambio | Por qué |
|---|---|
| `GET /vehiculos/` lo consultan también la Unidad minera y el Administrador | Para despachar (CA2.6) y por el menú del D05 (P-18) |
| `pedidos/services/divisor.py` y `historial.py` | Dividir al despachar, reponer y guardar qué despacho causó cada cambio |
| `atencion/services/traslado.py` | Lo que la atención hace cuando un ítem sale o llega |

### Verificación (22/12/2026)

| Qué | Resultado |
|---|---|
| Pruebas de la app | 71 pasan (682 en todo el backend, 98 % de cobertura) |
| Tablas frente a los scripts del D07 | Solo diferencias equivalentes |
| Colección de Postman completa (Newman, base recién creada) | 339 solicitudes y 481 comprobaciones, 0 fallos |

## Parte F · Frontend

| Paso | Estado | Fecha |
|---|---|---|
| F1 · Acceso a la API | ✅ `DespachosApiService` y `models/despacho.model.ts` | 22/12/2026 |
| F2 · Pantallas | ✅ W15, W16, W17 (guía), W18, W19, W20 y W21 | 22/12/2026 |
| F3 · Recorrido | ✅ Registro, guía, recepción con faltante; sin desbordes a 360, 768 y 1280 px | 22/12/2026 |
| F4 · Validación | ✅ Pruebas, ESLint, Prettier, legibilidad, estilos y compilación | 22/12/2026 |

Las pruebas del frontend se escribieron después del código (31 pruebas).

En el recorrido a 360 px se corrigieron la lista de recibidos, que quedaba aplastada; el ícono del botón «Confirmar recepción», que se cortaba; y el campo de comentario, que no tenía rótulo.

## Decisiones que tomé y conviene que revises (P-18)

| N.º | Decisión |
|---|---|
| 1 | La Unidad minera consulta los vehículos sin DNI ni teléfono |
| 2 | El conductor se elige entre los conductores habituales de los vehículos |
| 3 | La guía se imprime desde el navegador, sin biblioteca de PDF |
| 4 | La reposición se pide con la misma ruta de la recepción |
| 5 | Los avisos del despacho van a toda la sede |
| 6 | La recepción se puede confirmar por partes |
| 7 | Menos cantidad marcada como conforme queda como faltante |
| 8 | El Administrador consulta vehículos e historial, sin registrarlos |

## Cómo probarlo

1. Con la Oficina: «Despachos», «Nuevo despacho», «Ver guía» e imprimir.
2. Con la Unidad minera: «Recepción», confirmar con una cantidad menor y ver el faltante.
3. `make test` y la carpeta «08 · despachos» de Postman.

## Sin probar

La impresión en papel: se comprobó la vista de impresión del navegador.
