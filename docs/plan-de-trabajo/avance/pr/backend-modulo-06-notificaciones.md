## Módulo

- Módulo: 6 · `notificaciones` (parte B · backend)
- Historia: HU08
- Casos de uso: CU-08.1, CU-08.2 y CU-08.3
- Criterios cubiertos: HU08, salvo CA1.4 en pantalla (parte F)
- Hoja de avance: `docs/plan-de-trabajo/avance/modulo-06-notificaciones.md`

## Antes

Nadie se enteraba de un pedido, una consulta o una asignación sin abrir el sistema.

## Después

- Bandeja de avisos por persona y suscripción del navegador para Web Push.
- Avisos de pedidos nuevos y urgentes, asignaciones, consultas y respuestas, no envíos, postergaciones y anulaciones.
- Alertas por pedidos sin leer o sin decisión fuera de plazo.
- Servicio `cron` con las tareas programadas, incluidos los postergados.

## Cómo

- `notificaciones` solo se suscribe a eventos; los implicados viajan en `EventoDominio.para_avisar`.
- La bandeja se guarda en la transacción de la operación y el push sale con `on_commit`.
- Ruta nueva aprobada: `GET /suscripciones-push/clave-publica/`.
- Sin dependencias nuevas de Python (`pywebpush` ya estaba); la imagen instala `cron` (ADR-11).

Esta rama no se ejecuta sola: los cambios compartidos entre los módulos 6 a 9 van en la rama del módulo 9. Se integra en orden (6, 7, 8 y 9) y se prueba al final.

## Cómo probarlo

`make build && make up && make migrate`, `make test` y la carpeta «06 · notificaciones» de Postman.

## Lista de terminado (D04 §4.6)

- [x] Cada criterio que resuelve el servidor tiene su prueba y todas pasan (682 con los módulos 7 a 9, 98 % de cobertura)
- [x] Respeta las capas y las dependencias entre apps
- [x] Registra auditoría y respeta el perfil
- [x] Colección de Postman en verde contra Docker (339 solicitudes y 481 comprobaciones; 25 de la carpeta 06)
- [x] Commits convencionales que citan la HU
- [x] Documentación actualizada
