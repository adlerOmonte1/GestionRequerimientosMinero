## Módulo

- Módulo: 8 · `despachos` (parte F · frontend)
- Historias: HU05 y HU06
- Casos de uso: CU-05.2 a CU-05.5 y CU-06.1 a CU-06.3
- Pantallas: W15 a W21
- Hoja de avance: `docs/plan-de-trabajo/avance/modulo-08-despachos.md`

## Antes

Los menús «Despachos», «Recepción» y «Vehículos» abrían pantallas pendientes.

## Después

- Lista y registro de despachos, guía para imprimir y detalle.
- Recepción en el teléfono, ítem por ítem.
- Vehículos con su historial.

## Cómo

- Feature `despachos` con `data-access/`, `pages/`, `ui/` y `reglas/`.
- Las pruebas se escribieron después del código.

## Cómo probarlo

Con la Oficina, «Nuevo despacho» y «Ver guía»; con la Unidad minera, «Recepción».

Las ramas de frontend de los módulos 6 a 9 se integran en orden y se prueban al final: las rutas y los estilos compartidos van en la del módulo 9.

## Lista de terminado (D04 §4.6)

- [x] Las pruebas pasan (356 en todo el frontend)
- [x] Las features no se importan entre sí y solo `data-access/` habla con la API
- [x] Pantallas recorridas contra la API, sin desbordes a 360, 768 y 1280 px
- [x] ESLint, Prettier, legibilidad, estilos y compilación sin problemas
- [x] Commits convencionales que citan la HU
- [x] Documentación y hoja de avance actualizadas
