# AGENTS.md · M07 Notificaciones y alertas

Instrucciones para programar este módulo. Se suman a las del `AGENTS.md` de la raíz.

## Alcance

- HU08 Recibir notificaciones y alertas: 3 funcionalidades, 14 criterios.
- Requerimientos: RF41, RF42, RF43.
- Nada fuera de esta lista se programa aquí. Si una funcionalidad necesita algo de otro módulo, se usa lo que ese módulo expone.

## Antes de escribir código

1. Lee el caso de uso en `casos-de-uso/` y sus RF en `requerimientos/`.
2. Lee `requerimientos/reglas-negocio.md`.
3. Revisa los endpoints, clases y tablas que el caso de uso nombra; están en `docs/arquitectura/api/README.md`, `docs/arquitectura/diseno/diseno-detallado.md` y el D07.
4. Escribe primero una prueba por criterio de aceptación.

## Dónde va el código

- Backend: `backend/apps/notificaciones/`. Puede importar de: notificaciones → solo common (se suscribe a eventos) (D08 §4.1).
- Frontend: Reportes y bandeja (ruta /notificaciones).

## Reglas del módulo

- Toda operación que cambie datos registra auditoría en la misma transacción (RF44, RNF12) y respeta el perfil (RNF11).

## Endpoints de este módulo (propuesta del D08 §6)

- `GET /notificaciones/ · POST /notificaciones/{id}/leida/` → Bandeja de notificaciones (Todos)
- `POST /suscripciones-push/` → Registrar la suscripción del navegador (Todos)

## Decisiones que aplican (cerradas el 17/12/2026)

- Suscripción del navegador en `POST /suscripciones-push/` (D08 §11 punto 3).
- Plazos de alerta: 30 minutos para urgentes y 180 para regulares, configurables en W31 (D07 §15 punto 5).

Si aparece algo que la documentación no resuelve, se anota en `docs/pendientes.md` y se pregunta (AGENTS.md raíz).
