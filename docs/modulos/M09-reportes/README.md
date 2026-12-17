# M09 · Reportes

| Campo | Valor |
|---|---|
| Épica | E09 |
| Historias | HU10 Obtener reportes e indicadores |
| Puntos | 10 |
| Requerimientos | RF51, RF52, RF53 |
| Reglas de negocio citadas | — |
| App del backend | `backend/apps/reportes` |
| Módulo del frontend | Reportes y bandeja (ruta /reportes) |

## Contenido

- [hu.md](hu.md): historias de usuario con todos sus criterios.
- [requerimientos/](requerimientos/README.md): un archivo por RF, más RNF y reglas de negocio.
- [casos-de-uso/](casos-de-uso/README.md): un caso de uso por funcionalidad.
- [diagramas/](diagramas/README.md): actividad del módulo, secuencia por caso de uso y pantallas.
- [AGENTS.md](AGENTS.md): reglas para programar este módulo.

## Trazabilidad

| Caso de uso | RF | Pantallas | Endpoints | Sprint |
|---|---|---|---|---|
| [CU-10.1](casos-de-uso/CU-10.1-emitir-reportes-de-gestion.md) Emitir reportes de gestión | RF51 | ver historia | pendiente | Sprint 5 |
| [CU-10.2](casos-de-uso/CU-10.2-calcular-los-indicadores-de-seguimiento.md) Calcular los indicadores de seguimiento | RF52 | ver historia | pendiente | Sprint 5 |
| [CU-10.3](casos-de-uso/CU-10.3-exportar-a-excel.md) Exportar a Excel | RF53 | ver historia | pendiente | Sprint 5 |

### Pantallas (D05)

| Pantalla | Perfil | Ruta | Historias |
|---|---|---|---|
| W04 Inicio · Administrador | Administrador | `#/inicio` | HU09, HU10 |
| W27 Reportes e indicadores | Administrador | `#/reportes` | HU10 |

### Diseño

- HU10 · clases (D08 §10): Paquete apps.reportes sobre las vistas del D07
- HU10 · tablas (D07 §14): v_pedido_resumen, v_tiempo_etapa_orden, historiales, índices de consulta
