## Módulo

- Módulo: 7 · `mantenimiento` (parte B · backend)
- Historia: HU07
- Casos de uso: CU-07.1 a CU-07.3 y CU-07.6 a CU-07.8
- Tablas: `equipo`, `orden_mantenimiento`, `historial_estado_orden`
- Hoja de avance: `docs/plan-de-trabajo/avance/modulo-07-mantenimiento.md`

## Antes

No había registro de los equipos que fallan ni de dónde están.

## Después

- Reportar una falla, seguirla por etapas y dar de baja el equipo.
- Tiempo fuera de operación por etapa (indicador I7) y ubicación de cada equipo.

## Cómo

- Máquina de estados de la orden según el D03 §8.2; lo demás responde 409.
- Decisiones por confirmar en `docs/pendientes.md` P-17.

## Cómo probarlo

`make test` y la carpeta «07 · mantenimiento» de Postman.

Las ramas de los módulos 6 a 9 no se ejecutan sueltas: lo compartido va en la del módulo 9. Se integran en orden (6, 7, 8 y 9) y se prueban al final.

## Lista de terminado (D04 §4.6)

- [x] Cada criterio que resuelve el servidor tiene su prueba y todas pasan (102 de la app; 682 en total, 98 % de cobertura)
- [x] Respeta las capas y las dependencias entre apps
- [x] Registra auditoría y respeta el perfil
- [x] Colección de Postman en verde contra Docker (339 solicitudes y 481 comprobaciones)
- [x] Commits convencionales que citan la HU
- [x] Documentación y hoja de avance actualizadas
