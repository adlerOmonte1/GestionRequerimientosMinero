# AGENTS.md · M06 Mantenimiento de equipos

Instrucciones para programar este módulo. Se suman a las del `AGENTS.md` de la raíz.

## Alcance

- HU07 Seguir los equipos en mantenimiento: 8 funcionalidades, 31 criterios.
- Requerimientos: RF32, RF33, RF34, RF35, RF36, RF37, RF38, RF39, RF40.
- Nada fuera de esta lista se programa aquí. Si una funcionalidad necesita algo de otro módulo, se usa lo que ese módulo expone.

## Antes de escribir código

1. Lee el caso de uso en `casos-de-uso/` y sus RF en `requerimientos/`.
2. Lee `requerimientos/reglas-negocio.md`, el diagrama de secuencia del caso de uso en `diagramas/secuencia/` y los estados en `docs/diagramas/estados.md`.
3. Revisa los endpoints, clases y tablas que el caso de uso nombra; están en `docs/arquitectura/api/README.md`, `docs/arquitectura/diseno/diseno-detallado.md` y el D07.
4. Escribe primero una prueba por criterio de aceptación.

## Dónde va el código

- Backend: `backend/apps/mantenimiento/`. Puede importar de: mantenimiento → common, catalogos (D08 §4.1).
- Frontend: Mantenimiento.

## Reglas del módulo

- Reglas de negocio que aplican: RN26. Implementa cada una donde indica `requerimientos/reglas-negocio.md`.
- Los cambios de estado solo los hace un caso de uso con la máquina de estados. Las transiciones son exactamente las del D03 §8; cualquier otra lanza `TransicionNoPermitida` (409).
- Toda operación que cambie datos registra auditoría en la misma transacción (RF44, RNF12) y respeta el perfil (RNF11).

## Endpoints de este módulo (propuesta del D08 §6)

- `GET y POST /ordenes/ · GET /ordenes/{codigo}/` → ReportarFalla y consulta (Mina reporta; Oficina gestiona)
- `POST /ordenes/{codigo}/cambiar-etapa/` → CambiarEtapaOrden (Oficina; Mina en las etapas marcadas (mina))
- `POST /ordenes/{codigo}/dar-de-baja/` → DarDeBajaEquipo (Oficina)
- `GET /ordenes/{codigo}/tiempos/` → ConsultarTiempos (Oficina, Administrador)
- `GET y POST /equipos/ · GET /equipos/ubicacion/ · GET /equipos/{id}/historial/` → RegistrarEquipo y consultas (Oficina, Mina)

## Decisiones que aplican (cerradas el 17/12/2026)

- Frentes o áreas iniciales: Campamento, Cocina, Frente de trabajo y Maquinaria; se completan al cargar los datos reales (D07 §15 punto 4).
- No se registra el costo de la reparación (D03 §13 punto 2).

Si aparece algo que la documentación no resuelve, se anota en `docs/pendientes.md` y se pregunta (AGENTS.md raíz).
