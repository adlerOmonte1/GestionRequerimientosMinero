## Módulo

- Módulo: 7 · `mantenimiento` (parte F · frontend)
- Historia: HU07
- Casos de uso: CU-07.1 a CU-07.3 y CU-07.6 a CU-07.8
- Pantallas: W22, W23 y W24
- Hoja de avance: `docs/plan-de-trabajo/avance/modulo-07-mantenimiento.md`

## Antes

El menú «Mantenimiento» abría una pantalla pendiente.

## Después

- Lista de órdenes con las cifras por etapa.
- Reportar una falla con foto y registrar un equipo nuevo.
- Detalle con historial, tiempos, cambio de etapa y baja.

## Cómo

- Feature `mantenimiento` con `data-access/`, `pages/`, `ui/` y `reglas/`.
- Las pruebas se escribieron después del código.

## Cómo probarlo

Con la Unidad minera, reportar una falla; con la Oficina, cambiar la etapa.

Las ramas de frontend de los módulos 6 a 9 se integran en orden y se prueban al final: las rutas y los estilos compartidos van en la del módulo 9.

## Lista de terminado (D04 §4.6)

- [x] Las pruebas pasan (356 en todo el frontend)
- [x] Las features no se importan entre sí y solo `data-access/` habla con la API
- [x] Pantallas recorridas contra la API, sin desbordes a 360, 768 y 1280 px
- [x] ESLint, Prettier, legibilidad, estilos y compilación sin problemas
- [x] Commits convencionales que citan la HU
- [x] Documentación y hoja de avance actualizadas
