## Módulo

- Módulo: 8 · `despachos` (parte B · backend)
- Historias: HU05 y HU06
- Casos de uso: CU-05.1 (CA1.4), CU-05.2 a CU-05.5, CU-06.1 a CU-06.3 y CU-07.4
- Tablas: `despacho` y `despacho_detalle`
- Hoja de avance: `docs/plan-de-trabajo/avance/modulo-08-despachos.md`

## Antes

Lo que llegaba al almacén no se podía enviar ni recibir en el sistema.

## Después

- Registrar, ajustar y anular despachos; guía; recepción con faltantes y reposición.
- Historial de viajes por vehículo.

## Cómo

- Al salir menos, la línea se divide (RN23); al llegar menos, queda el faltante (RN24).
- La Unidad minera y el Administrador consultan vehículos (P-18).
- Las pruebas de la API se escribieron después del código.

## Cómo probarlo

`make test` y la carpeta «08 · despachos» de Postman.

Las ramas de los módulos 6 a 9 no se ejecutan sueltas: lo compartido va en la del módulo 9. Se integran en orden (6, 7, 8 y 9) y se prueban al final.

## Lista de terminado (D04 §4.6)

- [x] Cada criterio que resuelve el servidor tiene su prueba y todas pasan (71 de la app; 682 en total, 98 % de cobertura)
- [x] Respeta las capas y las dependencias entre apps
- [x] Registra auditoría y respeta el perfil
- [x] Colección de Postman en verde contra Docker (339 solicitudes y 481 comprobaciones)
- [x] Commits convencionales que citan la HU
- [x] Documentación y hoja de avance actualizadas
