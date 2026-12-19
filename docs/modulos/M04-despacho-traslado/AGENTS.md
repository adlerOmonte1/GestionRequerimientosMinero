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

- Backend: `backend/apps/despachos/`. Puede importar de: despachos → common, atencion, mantenimiento, catalogos (D08 §4.1 y decisión B8).
- Vehículos y choferes son catálogo: sus modelos y el registro (CU-05.1) van en `backend/apps/catalogos/`. Se registran en el momento desde el formulario del despacho (CA1.4), sin ir a la pantalla de catálogos; cualquier usuario de oficina puede hacerlo (RN14). El historial por vehículo (CU-05.4) va en `despachos`.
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

## Decisiones que aplican (cerradas el 17/12/2026)

- Vehículos y choferes son catálogo (app `catalogos`); se registran en el momento desde el despacho (CU-05.1 CA1.4, RN14). Decisión B8.
- Clase de cada tipo de vehículo: Camioneta y Otro, MENOR; Volquete y Camión, MAYOR (D07 §15 punto 3).
- Ajuste de la salida con la acción `confirmar-salida` mientras no haya recepciones (D08 §11 punto 5).

Si aparece algo que la documentación no resuelve, se anota en `docs/pendientes.md` y se pregunta (AGENTS.md raíz).
