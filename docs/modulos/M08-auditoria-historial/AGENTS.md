# AGENTS.md · M08 Auditoría e historial

Instrucciones para programar este módulo. Se suman a las del `AGENTS.md` de la raíz.

## Alcance

- HU09 Consultar el historial y la auditoría: 4 funcionalidades, 13 criterios.
- Requerimientos: RF44, RF45, RF46, RF47.
- Nada fuera de esta lista se programa aquí. Si una funcionalidad necesita algo de otro módulo, se usa lo que ese módulo expone.

## Antes de escribir código

1. Lee el caso de uso en `casos-de-uso/` y sus RF en `requerimientos/`.
2. Lee `requerimientos/reglas-negocio.md`.
3. Revisa los endpoints, clases y tablas que el caso de uso nombra; están en `docs/arquitectura/api/README.md`, `docs/arquitectura/diseno/diseno-detallado.md` y el D07.
4. Escribe primero una prueba por criterio de aceptación.

## Dónde va el código

- Backend: `backend/apps/auditoria/`. Puede importar de: auditoria → solo common (se suscribe a eventos) (D08 §4.1).
- Frontend: Reportes y bandeja (rutas /buscar, /auditoria).

## Reglas del módulo

- Toda operación que cambie datos registra auditoría en la misma transacción (RF44, RNF12) y respeta el perfil (RNF11).

## Endpoints de este módulo (propuesta del D08 §6)

- `GET /pedidos/ · GET /pedidos/{codigo}/` → Consulta (solo lectura) (Mina, Oficina, Administrador)

## Decisiones que aplican (cerradas el 17/12/2026)

- Rutas de historial y auditoría definidas el 17/12/2026 en la tabla de la API.

Si aparece algo que la documentación no resuelve, se anota en `docs/pendientes.md` y se pregunta (AGENTS.md raíz).
