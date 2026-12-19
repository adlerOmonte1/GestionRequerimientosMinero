# AGENTS.md · M09 Reportes

Instrucciones para programar este módulo. Se suman a las del `AGENTS.md` de la raíz.

## Alcance

- HU10 Obtener reportes e indicadores: 3 funcionalidades, 9 criterios.
- Requerimientos: RF51, RF52, RF53.
- Nada fuera de esta lista se programa aquí. Si una funcionalidad necesita algo de otro módulo, se usa lo que ese módulo expone.

## Antes de escribir código

1. Lee el caso de uso en `casos-de-uso/` y sus RF en `requerimientos/`.
2. Lee `requerimientos/reglas-negocio.md`.
3. Revisa los endpoints, clases y tablas que el caso de uso nombra; están en `docs/arquitectura/api/README.md`, `docs/arquitectura/diseno/diseno-detallado.md` y el D07.
4. Escribe primero una prueba por criterio de aceptación.

## Dónde va el código

- Backend: `backend/apps/reportes/`. Puede importar de: reportes → common, pedidos, despachos, mantenimiento (D08 §4.1).
- Frontend: Reportes y bandeja (ruta /reportes).

## Reglas del módulo

- Toda operación que cambie datos registra auditoría en la misma transacción (RF44, RNF12) y respeta el perfil (RNF11).

## Decisiones que aplican (cerradas el 17/12/2026)

- Rutas de reportes e indicadores definidas el 17/12/2026; Excel con openpyxl 3.1 (B4).

Si aparece algo que la documentación no resuelve, se anota en `docs/pendientes.md` y se pregunta (AGENTS.md raíz).
