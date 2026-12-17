# Módulos

Un módulo por épica del D04. Cada uno tiene la misma forma:

```text
Mxx-nombre/
├── README.md        # resumen y trazabilidad
├── AGENTS.md        # reglas para programar este módulo
├── hu.md            # historias de usuario con todos sus criterios (copia del D04)
├── requerimientos/  # un archivo por RF, más no-funcionales.md y reglas-negocio.md
├── casos-de-uso/    # un caso de uso por funcionalidad del D04
└── diagramas/
    ├── actividad.md # flujo del módulo con carriles
    └── secuencia/   # un diagrama de secuencia por caso de uso
```

| Módulo | Épica | Historias | RF | Casos de uso | Puntos | Sprints |
|---|---|---|---|---|---|---|
| [M01 Acceso, usuarios y catálogos](M01-acceso-usuarios-catalogos/README.md) | E01 | HU01 | RF01, RF02, RF03, RF04, RF48, RF49, RF50 | 6 | 17 | S1, S4, S5 |
| [M02 Registro de pedidos](M02-registro-pedidos/README.md) | E02 | HU02 | RF05, RF06, RF07, RF08, RF09, RF10, RF11, RF12, RF13 | 8 | 33 | S1, S2, S3, S4 |
| [M03 Atención en la oficina](M03-atencion-oficina/README.md) | E03 | HU03, HU04 | RF14, RF15, RF16, RF17, RF18, RF19, RF20, RF21, RF23 (RF22 retirado) | 9 | 38 | S1, S2, S3, S4, S5 |
| [M04 Despacho y traslado](M04-despacho-traslado/README.md) | E04 | HU05 | RF24, RF25, RF26, RF27, RF28, RF54 | 5 | 20 | S3, S5 |
| [M05 Recepción y faltantes](M05-recepcion-faltantes/README.md) | E05 | HU06 | RF29, RF30, RF31 | 3 | 10 | S3, S5 |
| [M06 Mantenimiento de equipos](M06-mantenimiento-equipos/README.md) | E06 | HU07 | RF32, RF33, RF34, RF35, RF36, RF37, RF38, RF39, RF40 | 8 | 28 | S4, S5 |
| [M07 Notificaciones y alertas](M07-notificaciones-alertas/README.md) | E07 | HU08 | RF41, RF42, RF43 | 3 | 14 | S2, S4, S5 |
| [M08 Auditoría e historial](M08-auditoria-historial/README.md) | E08 | HU09 | RF44, RF45, RF46, RF47 | 4 | 16 | S1, S3, S5 |
| [M09 Reportes](M09-reportes/README.md) | E09 | HU10 | RF51, RF52, RF53 | 3 | 10 | S5 |

El diagrama de casos de uso de todo el sistema está en [docs/diagramas/casos-de-uso.md](../diagramas/casos-de-uso.md).

Cada caso de uso se llama `CU-<historia>.<funcionalidad>`; por ejemplo, CU-04.6 es la funcionalidad 6 de HU04.
