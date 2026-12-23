---
name: eventos-auditoria-notificaciones
description: Implementa el patrón Observer del sistema: eventos de dominio publicados por los casos de uso, el suscriptor de auditoría (tabla evento_auditoria solo de inserción, en la misma transacción), el suscriptor de notificaciones (destinatarios, bandeja interna, Web Push con VAPID después del COMMIT, reintentos), el registro de inicios de sesión y las tareas de cron de alertas. Úsala cuando el usuario diga «auditoría», «notificación», «push», «aviso», «bandeja de notificaciones», «alerta por plazo», «evento», «suscriptor», «VAPID», o al implementar M07, M08 o cualquier caso de uso que deba avisar a alguien.
---

# Eventos, auditoría y notificaciones

| Fase | Entradas | Salida |
|---|---|---|
| Sprint 1 (auditoría base) y Sprint 2 (avisos) en adelante | Evento de un caso de uso | Auditoría y avisos correctos, sin acoplar apps |

## Meta

Que toda operación quede auditada y avise a quien corresponde, sin que ninguna app llame directamente a `auditoria` ni a `notificaciones`.

## Cuándo usarla

- Al crear las apps `auditoria` (M08) y `notificaciones` (M07).
- Cuando un caso de uso nuevo publica un evento que antes no existía.
- Al programar los comandos de cron.

## Fuentes de verdad

| Qué | Dónde |
|---|---|
| Observer, eventos y transacción | `docs/arquitectura/diseno/diseno-detallado.md` (D08 §3.2, §3.4, §5.5) |
| Reglas de notificación | `docs/arquitectura/diseno/sin-conexion-y-notificaciones.md` (D06 §12) |
| Auditoría inalterable | ADR-07, HT02 CA4, RNF12, `docs/arquitectura/adr/` |
| Push | ADR-06, `docs/arquitectura/adr/` |
| Casos de uso de M07 | `docs/modulos/M07-notificaciones-alertas/` |
| Casos de uso de M08 | `docs/modulos/M08-auditoria-historial/` |
| Tablas | `evento_auditoria`, `notificacion`, `suscripcion_push`, `parametro_sistema` en `docs/diagramas/entidad-relacion.md` |
| Comandos de cron | `docs/arquitectura/infraestructura/entorno-desarrollo.md` |

## Flujo

```mermaid
sequenceDiagram
    participant CU as Caso de uso
    participant PUB as PublicadorEventos
    participant AUD as auditoria.guardar_evento
    participant NOT as notificaciones (módulo 6)
    participant DB as PostgreSQL
    participant PUSH as Servicio Web Push
    CU->>PUB: publica EventoDominio (dentro de la transacción)
    PUB->>AUD: guardar_evento(evento)
    AUD->>DB: INSERT evento_auditoria
    PUB->>NOT: manejar(evento)
    NOT->>NOT: ResolutorDestinatarios, sin el autor
    NOT->>DB: INSERT notificacion (bandeja)
    CU->>DB: COMMIT
    NOT-)PUSH: on_commit: CanalWebPush
    alt 404 o 410
        NOT->>DB: desactiva la suscripción
    else otro error
        NOT->>DB: queda pendiente, reintentar_push cada 5 min, hasta 3 veces
    end
```

## Procedimiento

1. **Evento:** `common/eventos.py` define `EventoDominio` (nombre, `accion`, `entidad`, `entidad_id`, `usuario_id`, `codigo_entidad`, valores anteriores y nuevos, motivo, IP) y el dominio `Accion.OPCIONES`. La función del servicio lo publica **dentro** de su `transaction.atomic()` con `publicador.publicar(...)`.
2. **Antes de publicar, comprueba que el evento cabe en `evento_auditoria`:** `codigo_entidad` admite 20 caracteres y es solo para códigos cortos (PED-, DES-, MAN-, la placa); un nombre o una clave larga va en `valores_*`. `entidad` es el nombre de la tabla. **Nunca** contraseñas, ni siquiera cifradas, ni datos personales protegidos (RNF13).
3. **Auditoría** (`apps/auditoria`, ya construida):
   - `services/auditoria.py` · `guardar_evento` es el único punto que escribe; `apps.py` lo suscribe en `ready()`. Un módulo nuevo **no toca** esta app: solo publica.
   - Los inicios de sesión son eventos como los demás (`cuentas` los publica); no hay un `ReceptorSesion` aparte.
   - Sin ruta ni método para modificar o borrar; la base lo impide con permisos y disparadores (CA1.2, HT02 CA4).
   - Cada módulo nuevo agrega una prueba de API que hace su operación y comprueba la fila de auditoría.
4. **Notificaciones** (`apps/notificaciones`, módulo 6):
   - Un suscriptor más, registrado igual que la auditoría. Decide destinatarios (pedido nuevo → toda la oficina; asignación, consulta y respuesta → solo implicados; nunca el autor, CU-08.1 CA1.1 a CA1.3), arma título, mensaje y enlace (CA1.5).
   - La bandeja se guarda siempre, en la misma transacción; el Web Push sale con `transaction.on_commit` (CU-08.2 CA2.4, D06 §12.1). Un fallo del push nunca tumba la operación.
   - `notificaciones` no importa ninguna app: lo que necesita saber llega en `EventoDominio.para_avisar` (ids de los implicados y los textos cortos), que la auditoría no guarda. Quién recibe y qué se dice lo decide `notificaciones`.
   - Un evento que no cambia ningún registro (`AlertaPedido`) se publica con `se_audita=False`.
5. **Cron** (comandos de gestión, ADR-11): `alertas_por_plazo` y `reintentar_push` cada 5 minutos, `reactivar_postergados` a las 00:05 (propuesta D08 §11), `respaldar_bd` a las 02:00. `alertas_por_plazo` vive en `pedidos` (conoce los pedidos y los plazos de `parametro_sistema`) y publica `AlertaPedido`; `notificaciones` no repite la alerta de una misma condición (CU-08.3). Los corre el servicio `cron` de `docker-compose.yml` con `infra/cron/`.
6. Registra cada suscriptor en `ready()` de su app.

## Reglas

- Nadie importa `auditoria` ni `notificaciones` (D08 §4.1). Tampoco sus pruebas importan otras apps: provocan las operaciones por sus rutas (lo comprueba `test_dependencias_entre_apps.py`).
- Auditoría y bandeja dentro de la transacción; push fuera.
- Un evento nuevo se documenta en el diagrama de secuencia del caso de uso que lo publica.
- Sin WebSocket: las pantallas consultan la bandeja cada 60 segundos mientras están visibles (D06 §12.1).

## Lista de verificación

- [ ] Cada caso de uso que escribe publica su evento, también los comandos de gestión que crean datos.
- [ ] `codigo_entidad` de 20 caracteres como mucho; sin contraseñas ni datos protegidos.
- [ ] Auditoría con valores anterior y posterior; revertida si la operación falla.
- [ ] Destinatarios correctos y sin el autor.
- [ ] Push solo después del COMMIT, con manejo de 404/410 y reintentos.
- [ ] Comandos de cron con las pruebas de CU-08.3.

## Skills relacionadas

- `caso-de-uso-backend` (quien publica), `pruebas-desde-criterios`, `validar-contra-docs`.
