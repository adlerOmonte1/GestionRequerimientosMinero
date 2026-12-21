# AGENTS.md · M05 Recepción y faltantes

Instrucciones para programar este módulo. Se suman a las del `AGENTS.md` de la raíz.

## Alcance

- HU06 Confirmar la recepción y resolver los faltantes: 3 funcionalidades, 13 criterios.
- Requerimientos: RF29, RF30, RF31.
- Nada fuera de esta lista se programa aquí. Si una funcionalidad necesita algo de otro módulo, se usa lo que ese módulo expone.

## Antes de escribir código

1. Lee el caso de uso en `casos-de-uso/` y sus RF en `requerimientos/`.
2. Lee `requerimientos/reglas-negocio.md`, el diagrama de secuencia del caso de uso en `diagramas/secuencia/` y los estados en `docs/diagramas/estados.md`.
3. Revisa los endpoints, clases y tablas que el caso de uso nombra; están en `docs/arquitectura/api/README.md`, `docs/arquitectura/diseno/diseno-detallado.md` y el D07.
4. Escribe primero una prueba por criterio de aceptación.

## Dónde va el código

- Backend: `backend/apps/despachos/`. Puede importar de: despachos → common, atencion, mantenimiento (D08 §4.1).
- Frontend: Despachos (ruta /recepcion).

## Reglas del módulo

- Reglas de negocio que aplican: RN24. Implementa cada una donde indica `requerimientos/reglas-negocio.md`.
- Los cambios de estado solo los hace un caso de uso con la máquina de estados. Las transiciones son exactamente las del D03 §8; cualquier otra lanza `TransicionNoPermitida` (409).
- Toda operación que cambie datos registra auditoría en la misma transacción (RF44, RNF12) y respeta el perfil (RNF11).

## Endpoints de este módulo (propuesta del D08 §6)

- `POST /despachos/{codigo}/recepcion/` → ConfirmarRecepcion, GenerarReposicion (Sede de destino)

## Decisiones que aplican (cerradas el 17/12/2026)

- Ninguna propia.

Si aparece algo que la documentación no resuelve, se anota en `docs/pendientes.md` y se pregunta (AGENTS.md raíz).
