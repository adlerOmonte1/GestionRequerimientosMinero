## Módulo

- Módulo: 6 · `notificaciones` (parte F · frontend)
- Historia: HU08
- Casos de uso: CU-08.1 y CU-08.2
- Pantallas: W25 y el aviso para activar las notificaciones
- Hoja de avance: `docs/plan-de-trabajo/avance/modulo-06-notificaciones.md`

## Antes

No había bandeja ni campana: nadie veía los avisos que ya guardaba el servidor.

## Después

- Campana con el número de avisos sin leer y la W25 agrupada por día.
- Tocar un aviso lo marca como leído y abre su registro.
- Banda para activar las notificaciones del teléfono, con los pasos para iPhone.

## Cómo

- Carpeta `notificaciones-push/` con su `data-access/`; la W25 en `features/reportes-bandeja/`.
- El service worker de pedidos muestra el aviso que llega.
- Estilos solo en `src/styles/`.

## Cómo probarlo

Con cualquier perfil: la campana, la W25 y «Activar notificaciones» desde el inicio. Para recibir un aviso real hacen falta HTTPS y claves VAPID en `.env`.

Las ramas de frontend de los módulos 6 a 9 se integran en orden y se prueban al final: las rutas y los estilos compartidos van en la del módulo 9.

## Lista de terminado (D04 §4.6)

- [x] Las pruebas pasan (356 en todo el frontend)
- [x] Las features no se importan entre sí y solo `data-access/` habla con la API
- [x] Pantallas recorridas a 360, 768 y 1280 px
- [x] ESLint, Prettier, legibilidad, estilos y compilación sin problemas
- [ ] Un aviso recibido en un teléfono real (pendiente: necesita HTTPS)
- [x] Documentación y hoja de avance actualizadas
