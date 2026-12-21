## Módulo

- Módulo: 3 · `auditoria` (parte B · backend)
- Historias: HU09
- Casos de uso: CU-09.1 Auditar cada operación, CU-09.4 Consultar la auditoría
- Criterios cubiertos: CA1.1 a CA1.4 y CA4.1 a CA4.3
- Hoja de avance: `docs/plan-de-trabajo/avance/modulo-03-auditoria.md`

## Antes

Cada servicio de `cuentas` y `catalogos` publicaba su evento, pero nadie lo guardaba: no quedaba rastro de quién hizo qué.

## Después

- Toda creación, cambio, desactivación y cada ingreso (correcto o fallido) queda en `evento_auditoria`, en la misma transacción que la operación.
- El Administrador consulta la auditoría con filtros por usuario, operación, entidad, fechas (hora de Lima) y texto, y abre un registro para ver lo anterior y lo nuevo.
- Nadie puede modificar ni borrar un registro: la API no tiene esas rutas y la base lo rechaza.

## Cómo

- `apps/auditoria`: modelo y migración iguales al D07 (con sus disparadores), `services/auditoria.py` como único punto de escritura, suscrito en `apps.py`, repositorio, filtro, serializador y vista de solo lectura.
- Dos correcciones que hacía falta: el evento de parámetros ya no pone la clave en `codigo_entidad` (no le cabe) y `crear_administrador` ahora publica su evento.
- Decisiones para revisar y pendientes P-08: hoja de avance.

## Cómo probarlo

Carpeta «03 · auditoria» de la colección de Postman (o las tres juntas: 98 solicitudes), con `make migrate` aplicado.

## Lista de terminado (D04 §4.6)

- [x] Cada criterio tiene su prueba y todas pasan
- [x] Respeta las capas y las dependencias entre apps
- [x] Respeta el perfil (solo Administrador)
- [x] Colección de Postman del módulo en verde contra Docker (Newman, 98 solicitudes, 0 fallos)
- [x] Commits convencionales que citan la HU
- [x] Documentación y hoja de avance actualizadas
