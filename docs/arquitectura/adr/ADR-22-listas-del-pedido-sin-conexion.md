# ADR-22 · Las listas del pedido se guardan para trabajar sin conexión

> Decisión del usuario del 21/12/2026. Excepción al D06 §8.4. Índice: [README.md](README.md).

| **Estado**                 | Aceptada (21/12/2026) |
|----------------------------|-----------------------|
| **Contexto**               | El pedido exige la unidad de medida (RF06), y RF08 pide crearlo sin conexión. El D06 §8.4 dice que en el teléfono no se guardan copias de datos del servidor. Si las listas de unidades, frentes y categorías solo existen mientras la app está abierta con señal, quien la abre sin conexión no puede armar un pedido. |
| **Decisión**               | El service worker de Angular guarda las respuestas de `GET /api/v1/catalogos/unidades-medida/`, `…/frentes-area/` y `…/categorias-item/` (`dataGroups` de `ngsw-config.json`, estrategia `freshness`: primero la red, y la copia solo si no responde). Además, para poder abrir la aplicación sin señal, se guarda en `localStorage` quién entró por última vez (nombre, perfil y cargo; nunca la sesión ni la contraseña); se borra al cerrar o vencer la sesión. IndexedDB sigue guardando solo borradores. Ningún otro dato del servidor se guarda. |
| **Alternativas evaluadas** | Respetar el D06 sin excepción: incumple RF08 al abrir la app sin señal. Escribir las unidades dentro de la aplicación: se desactualizan cuando el Administrador las cambia. |
| **Consecuencias**          | Son listas pequeñas que casi no cambian; con señal siempre se piden al servidor. Solo aplica a la aplicación instalada o compilada para producción (el service worker no corre en el servidor de desarrollo). |
| **Requerimientos**         | RF08, RNF06 |
| **Historias**              | HU02 |
