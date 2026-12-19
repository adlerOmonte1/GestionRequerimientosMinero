# AGENTS.md · M02 Registro de pedidos

Instrucciones para programar este módulo. Se suman a las del `AGENTS.md` de la raíz.

## Alcance

- HU02 Registrar y gestionar los pedidos de la unidad minera: 8 funcionalidades, 36 criterios.
- Requerimientos: RF05, RF06, RF07, RF08, RF09, RF10, RF11, RF12, RF13.
- Nada fuera de esta lista se programa aquí. Si una funcionalidad necesita algo de otro módulo, se usa lo que ese módulo expone.

## Antes de escribir código

1. Lee el caso de uso en `casos-de-uso/` y sus RF en `requerimientos/`.
2. Lee `requerimientos/reglas-negocio.md`, el diagrama de secuencia del caso de uso en `diagramas/secuencia/` y los estados en `docs/diagramas/estados.md`.
3. Revisa los endpoints, clases y tablas que el caso de uso nombra; están en `docs/arquitectura/api/README.md`, `docs/arquitectura/diseno/diseno-detallado.md` y el D07.
4. Escribe primero una prueba por criterio de aceptación.

## Dónde va el código

- Backend: `backend/apps/pedidos/`. Puede importar de: pedidos → common, cuentas, catalogos (D08 §4.1).
- Frontend: Pedidos.

## Reglas del módulo

- Reglas de negocio que aplican: RN20. Implementa cada una donde indica `requerimientos/reglas-negocio.md`.
- Los cambios de estado solo los hace un caso de uso con la máquina de estados. Las transiciones son exactamente las del D03 §8; cualquier otra lanza `TransicionNoPermitida` (409).
- Toda operación que cambie datos registra auditoría en la misma transacción (RF44, RNF12) y respeta el perfil (RNF11).

## Endpoints de este módulo (propuesta del D08 §6)

- `GET /pedidos/ · GET /pedidos/{codigo}/` → Consulta (solo lectura) (Mina, Oficina, Administrador)
- `POST /pedidos/` → RegistrarPedido (Mina; Oficina a nombre del solicitante)
- `POST /pedidos/{codigo}/agregar-items/` → EditarItem (ítems nuevos) (Solicitante)
- `POST /pedidos/{codigo}/anular/` → AnularPedido (Solicitante, quien registró, Administrador)
- `PATCH /items/{id}/` → EditarItem (Solicitante, antes de la lectura)
- `POST /items/{id}/responder/` → Responder la consulta (Mina)
- `POST /items/{id}/anular/` → AnularItem (Solicitante, quien registró, Administrador)

## Decisiones que aplican (cerradas el 17/12/2026)

- Pedidos, despachos y órdenes se identifican por su código en la ruta (D08 §11 punto 1).

Si aparece algo que la documentación no resuelve, se anota en `docs/pendientes.md` y se pregunta (AGENTS.md raíz).
