## Módulo

- Módulo: 9 · `reportes` (parte F · frontend)
- Historias: HU10 y HU09 (búsqueda)
- Casos de uso: CU-10.1 a CU-10.3 y CU-09.3
- Pantallas: W04, W26 y W27
- Hoja de avance: `docs/plan-de-trabajo/avance/modulo-09-reportes.md`

## Antes

El Administrador no tenía inicio ni reportes y no se podía buscar.

## Después

- Inicio del Administrador, reportes con exportación y búsqueda desde la cabecera.
- Ya no quedan pantallas pendientes.

## Cómo

- En `features/reportes-bandeja/`; el buscador en `core/layout/buscador-global/`.
- Lleva las rutas, los permisos y los estilos compartidos de los módulos 6 a 9.
- Las pruebas se escribieron después del código.

## Cómo probarlo

Con cada perfil: inicio, menú completo y búsqueda. Con el Administrador, «Reportes».

Esta rama completa las de los módulos 6 a 8: se integra al final.

## Lista de terminado (D04 §4.6)

- [x] Las pruebas pasan (356 en todo el frontend)
- [x] Las features no se importan entre sí y solo `data-access/` habla con la API
- [x] Pantallas recorridas contra la API, sin desbordes a 360, 768 y 1280 px
- [x] ESLint, Prettier, legibilidad, estilos y compilación sin problemas
- [x] Commits convencionales que citan la HU
- [x] Documentación y hoja de avance actualizadas
