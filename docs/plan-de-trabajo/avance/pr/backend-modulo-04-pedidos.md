## Módulo

- Módulo: 4 · `pedidos` (parte B · backend)
- Historias: HU02 y HU09 (línea de tiempo)
- Casos de uso: CU-02.1 a CU-02.8, CU-09.2
- Criterios cubiertos: HU02 CA1.1 a CA8.4 en lo que no depende de módulos posteriores (P-10)
- Hoja de avance: `docs/plan-de-trabajo/avance/modulo-04-pedidos.md`

## Antes

No había pedidos: la app `pedidos` estaba vacía.

## Después

- Registrar un pedido con ítems y fotos, sin duplicar por `uuid_cliente`, también a nombre de otro.
- Corregir, agregar y anular ítems, anular el pedido y responder consultas, con control de versión (409).
- Estado calculado del pedido, línea de tiempo y código `PED-AAAA-NNNNN`.
- Corrección del módulo 1: «solo activos» de usuarios ignoraba `is_active=1`.

## Cómo

- `views → services → repositories → models`; el estado del ítem solo cambia por su máquina de estados.
- Todo cambio queda en el historial y en la auditoría en la misma transacción.

## Cómo probarlo

`make migrate`, `make test` y la carpeta «04 · pedidos» de la colección de Postman.

## Lista de terminado (D04 §4.6)

- [x] Cada criterio que resuelve el servidor tiene su prueba y todas pasan (337, 98 % de cobertura)
- [x] Respeta las capas y las dependencias entre apps
- [x] Respeta el perfil
- [x] Colección de Postman en verde contra Docker (131 solicitudes, 205 comprobaciones)
- [x] Commits convencionales que citan la HU
- [x] Documentación y hoja de avance actualizadas
