## Módulo

- Módulo: 9 · `reportes` (parte B · backend)
- Historias: HU10 y HU09 (búsqueda)
- Casos de uso: CU-10.1 a CU-10.3 y CU-09.3
- Tablas: ninguna nueva
- Hoja de avance: `docs/plan-de-trabajo/avance/modulo-09-reportes.md`

## Antes

No había indicadores, reportes, exportación ni búsqueda.

## Después

- Indicadores I1 a I7 del D02 y cinco reportes por periodo.
- Exportación a Excel para el Administrador.
- Filtros de búsqueda en pedidos, despachos y órdenes.

## Cómo

- Lee los modelos con el ORM; sin migraciones.
- Lleva lo compartido por los módulos 6 a 9: permisos, rutas, ajustes y piezas comunes.
- Decisiones por confirmar en `docs/pendientes.md` P-19.

## Cómo probarlo

`make build && make up && make migrate`, `make test` y la colección completa de Postman.

Esta rama completa las de los módulos 6 a 8: se integra al final.

## Lista de terminado (D04 §4.6)

- [x] Cada criterio que resuelve el servidor tiene su prueba y todas pasan (49 de la app; 682 en total, 98 % de cobertura)
- [x] Respeta las capas y las dependencias entre apps
- [x] Registra auditoría y respeta el perfil
- [x] Colección de Postman en verde contra Docker (339 solicitudes y 481 comprobaciones)
- [x] Commits convencionales que citan la HU
- [x] Documentación y hoja de avance actualizadas
