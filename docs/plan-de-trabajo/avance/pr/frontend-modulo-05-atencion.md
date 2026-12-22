## Módulo

- Módulo: 5 · `atencion` (parte F · frontend)
- Historias: HU03 y HU04
- Casos de uso: CU-03.1, CU-03.2, CU-04.1 a CU-04.6 y CU-04.8
- Pantallas: W03 y W09 a W14
- Hoja de avance: `docs/plan-de-trabajo/avance/modulo-05-atencion.md`

## Antes

Las opciones de la oficina abrían «Esta pantalla se construye en el módulo 5».

## Después

- Inicio de la oficina, bandeja, mis encargos y no enviados.
- El detalle del pedido registra la lectura y permite atender cada ítem.
- Pedido por llamada, con solicitante y canal de origen.

## Cómo

- Feature `atencion` con `data-access/`, `pages/`, `ui/` y `reglas/`.
- El detalle del pedido usa el contrato `shared/contratos/acciones-de-atencion.ts`: las features no se importan entre sí.
- Estilos solo en `src/styles/componentes/`.

## Cómo probarlo

Con un usuario de la Oficina: inicio, bandeja, un pedido, «Mis encargos», «No enviados» y «Pedido por llamada». Con uno de la Unidad minera, el detalle no muestra acciones de la oficina.

## Lista de terminado (D04 §4.6)

- [x] Las pruebas pasan (263, 88,8 % de líneas)
- [x] Las features no se importan entre sí y solo `data-access/` habla con la API
- [x] Pantallas recorridas a 360, 768 y 1280 px
- [x] ESLint, Prettier, legibilidad, estilos y compilación sin problemas
- [x] Commits convencionales que citan la HU
- [x] Documentación y hoja de avance actualizadas
