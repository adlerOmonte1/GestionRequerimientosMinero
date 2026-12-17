# AGENTS.md · M04 Despacho y traslado

Instrucciones para programar este módulo. Se suman a las del `AGENTS.md` de la raíz.

## Alcance

- HU05 Despachar con vehículo, conductor y guía impresa: 5 funcionalidades, 23 criterios.
- Requerimientos: RF24, RF25, RF26, RF27, RF28, RF54.
- Nada fuera de esta lista se programa aquí. Si una funcionalidad necesita algo de otro módulo, se usa lo que ese módulo expone.

## Antes de escribir código

1. Lee el caso de uso en `casos-de-uso/` y sus RF en `requerimientos/`.
2. Lee `requerimientos/reglas-negocio.md`, el diagrama de secuencia del caso de uso en `diagramas/secuencia/` y los estados en `docs/diagramas/estados.md`.
3. Revisa los endpoints, clases y tablas que el caso de uso nombra; están en `docs/arquitectura/api/README.md`, `docs/arquitectura/diseno/diseno-detallado.md` y el D07.
4. Escribe primero una prueba por criterio de aceptación.

## Dónde va el código

- Backend: `backend/apps/despachos/`. Puede importar de: despachos → core, atencion, mantenimiento (D08 §4.1).
- Frontend: Despachos.

## Reglas del módulo

- Reglas de negocio que aplican: RN23. Implementa cada una donde indica `requerimientos/reglas-negocio.md`.
- Los cambios de estado solo los hace un caso de uso con la máquina de estados. Las transiciones son exactamente las del D03 §8; cualquier otra lanza `TransicionNoPermitida` (409).
- Toda operación que cambie datos registra auditoría en la misma transacción (RF44, RNF12) y respeta el perfil (RNF11).

## Endpoints de este módulo (propuesta del D08 §6)

- `GET y POST /despachos/ · GET /despachos/{codigo}/` → RegistrarDespacho y consulta (Oficina; Mina solo hacia la oficina)
- `GET /despachos/{codigo}/guia/` → GenerarGuia (Oficina, Mina)
- `POST /despachos/{codigo}/confirmar-salida/` → ConfirmarSalida (ajuste de la salida) (Quien registró, Oficina)
- `POST /despachos/{codigo}/anular/` → AnularDespacho (Quien registró, Oficina, Administrador)
- `GET y POST /vehiculos/ · GET /vehiculos/{id}/historial/` → RegistrarVehiculoConConductor y consulta (Oficina)

## Pendientes que afectan a este módulo

- D07 §15.3: clase de cada tipo de vehículo
- D08 §11.5: acción confirmar-salida (CA2.8)

Mientras un punto siga pendiente, usa la propuesta del documento y deja un comentario `# PENDIENTE: <referencia>` en el código.
