# AGENTS.md · M03 Atención en la oficina

Instrucciones para programar este módulo. Se suman a las del `AGENTS.md` de la raíz.

## Alcance

- HU03 Recibir y leer los pedidos en la oficina: 2 funcionalidades, 7 criterios.
- HU04 Decidir y gestionar la atención de cada ítem: 7 funcionalidades vigentes y 34 criterios (CU-04.7 retirada el 17/12/2026).
- Requerimientos: RF14, RF15, RF16, RF17, RF18, RF19, RF20, RF21, RF23. RF22 (monto de lo comprado) y CU-04.7 están retirados: no se programan.
- Nada fuera de esta lista se programa aquí. Si una funcionalidad necesita algo de otro módulo, se usa lo que ese módulo expone.

## Antes de escribir código

1. Lee el caso de uso en `casos-de-uso/` y sus RF en `requerimientos/`.
2. Lee `requerimientos/reglas-negocio.md`, el diagrama de secuencia del caso de uso en `diagramas/secuencia/` y los estados en `docs/diagramas/estados.md`.
3. Revisa los endpoints, clases y tablas que el caso de uso nombra; están en `docs/arquitectura/api/README.md`, `docs/arquitectura/diseno/diseno-detallado.md` y el D07.
4. Escribe primero una prueba por criterio de aceptación.

## Dónde va el código

- Backend: `backend/apps/atencion/`, `backend/apps/pedidos/`. Puede importar de: atencion → common, pedidos; pedidos → common, cuentas, catalogos (D08 §4.1).
- Frontend: Atención.

## Reglas del módulo

- Reglas de negocio que aplican: RN02, RN07, RN08, RN22, RN25. Implementa cada una donde indica `requerimientos/reglas-negocio.md`.
- Los cambios de estado solo los hace un caso de uso con la máquina de estados. Las transiciones son exactamente las del D03 §8; cualquier otra lanza `TransicionNoPermitida` (409).
- Toda operación que cambie datos registra auditoría en la misma transacción (RF44, RNF12) y respeta el perfil (RNF11).

## Endpoints de este módulo (propuesta del D08 §6)

- `POST /pedidos/{codigo}/leido/` → MarcarLeido (Oficina)
- `POST /items/{id}/decidir/` → DecidirAtencionItem (Oficina)
- `POST /items/{id}/asignar/` → AsignarResponsables (Oficina)
- `POST /items/{id}/marcar-comprado/` → MarcarComprado (Oficina)
- `POST /items/{id}/revertir/` → RevertirDecision (Oficina)
- `POST /items/{id}/reevaluar/` → ReevaluarNoEnviado (Oficina)

## Decisiones que aplican (cerradas el 17/12/2026)

- No se registra el monto de lo comprado: RF22 y CU-04.7 retirados, sin columna `monto_compra` (D03 §13 punto 1).
- Proveedor como texto libre opcional; lo ya escrito se ofrece como sugerencia (CU-04.3 CA3.3), sin catálogo (D07 §15 punto 7).
- Los ítems postergados se reactivan con el comando `reactivar_postergados` a las 00:05 de Lima (D08 §11 punto 2, RN10).
- Nombres de los eventos de la máquina de estados: los del D08 §11 punto 4.

Si aparece algo que la documentación no resuelve, se anota en `docs/pendientes.md` y se pregunta (AGENTS.md raíz).
