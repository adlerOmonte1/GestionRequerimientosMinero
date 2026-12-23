# Módulo 7 · `mantenimiento`

| Campo | Valor |
|---|---|
| Carpeta del backend | `backend/apps/mantenimiento/` |
| Frontend | `frontend/src/app/features/mantenimiento/` |
| Casos de uso | CU-07.1 a CU-07.3, CU-07.6 a CU-07.8, CU-07.5 (CA5.2) y CU-09.2 |
| Pantallas | W22, W23 y W24 |
| Ramas | `feat/backend/modulo-07-mantenimiento` (parte B) y `feat/frontend/modulo-07-mantenimiento` (parte F) |
| Estado | ✅ Partes B y F verificadas en Docker (22/12/2026) |

## Parte B · Backend

| Paso | Estado | Fecha |
|---|---|---|
| B0 · Preparación | ✅ Sin ficha aparte: se construyó de corrido | 22/12/2026 |
| B1 · Datos | ✅ `equipo`, `orden_mantenimiento`, `historial_estado_orden` | 22/12/2026 |
| B2 · Reglas | ✅ Estados de la orden (D03 §8.2), casos de uso, tiempos por etapa y eventos | 22/12/2026 |
| B3 · API y Postman | ✅ Carpeta «07 · mantenimiento» (35 solicitudes) | 22/12/2026 |
| B4 · Validación | ✅ Pruebas, ruff, legibilidad y Newman en verde | 22/12/2026 |

### Rutas (`/api/v1/`)

| Ruta | Qué hace |
|---|---|
| `GET/POST /equipos/` | Listar y registrar equipos |
| `GET /equipos/{id}/historial/`, `GET /equipos/ubicacion/` | Órdenes anteriores de un equipo y dónde está cada uno |
| `GET/POST /ordenes/`, `GET /ordenes/{codigo}/` | Lista, reporte de falla y detalle |
| `POST /ordenes/{codigo}/cambiar-etapa/`, `…/dar-de-baja/` | Avanzar la orden o dar de baja el equipo |
| `GET /ordenes/{codigo}/foto/`, `…/tiempos/` | La foto de la falla y el tiempo de cada etapa |

### Cómo funciona, por capas

| Archivo | Qué hace |
|---|---|
| `services/estados.py` | La máquina de estados de la orden; lo que no está en el D03 responde 409 |
| `services/ordenes.py`, `equipos.py` | Reportar, cambiar de etapa, dar de baja y registrar equipos |
| `services/tiempos.py` | Cuánto lleva fuera de operación y en qué etapa se fue (indicador I7) |
| `services/validadores.py`, `eventos.py`, `consultas.py` | Mensajes de cada criterio, eventos para auditoría y avisos, y ubicaciones |

### Verificación (22/12/2026)

| Qué | Resultado |
|---|---|
| Pruebas de la app | 102 pasan (682 en todo el backend, 98 % de cobertura) |
| `ruff`, legibilidad, documentación | Sin problemas |
| Colección de Postman completa (Newman, base recién creada) | 339 solicitudes y 481 comprobaciones, 0 fallos |

## Parte F · Frontend

| Paso | Estado | Fecha |
|---|---|---|
| F1 · Acceso a la API | ✅ `MantenimientoApiService` y `models/mantenimiento.model.ts` | 22/12/2026 |
| F2 · Pantallas | ✅ W22, W23, W24 y sus diálogos (equipo nuevo, etapa, baja) | 22/12/2026 |
| F3 · Recorrido | ✅ Contra la API de Docker; sin desbordes a 360, 768 y 1280 px | 22/12/2026 |
| F4 · Validación | ✅ Pruebas, ESLint, Prettier, legibilidad, estilos y compilación | 22/12/2026 |

Las pruebas del frontend se escribieron después del código (22 pruebas).

## Decisiones que tomé y conviene que revises (P-17)

| N.º | Decisión | Por qué |
|---|---|---|
| 1 | Ruta `GET /ordenes/{codigo}/foto/` | Igual que la foto de un ítem |
| 2 | La W23 pide solo la fecha de la falla | El D07 no guarda la hora |
| 3 | Un equipo se nombra «tipo marca modelo · código» | `equipo` no tiene frente ni área |
| 4 | Con un tercero responsable, «quien lo encargó» es quien registra | El D07 admite uno de los dos responsables |
| 5 | Los tiempos incluyen «Espera en la unidad minera» | La W24 la dibuja, además de las cinco etapas del CA7.1 |
| 6 | La W24 muestra «Fecha de la falla» en lugar del «Costo estimado» | El costo está fuera del alcance (D03 §13.2) |

## Cómo probarlo

1. Con un usuario de la Unidad minera: «Mantenimiento», «Reportar falla» (con «Registrar equipo») y el detalle.
2. Con uno de la Oficina: cambiar la etapa desde el detalle y dar de baja.
3. `make test` y la carpeta «07 · mantenimiento» de Postman.
