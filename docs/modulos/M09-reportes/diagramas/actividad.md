# M09 · Reportes · Diagrama de actividad

Reportes: el recorrido completo del módulo, con un carril por participante. El detalle de cada paso está en los [diagramas de secuencia](README.md#secuencia-un-diagrama-por-caso-de-uso).

```mermaid
flowchart TD
    subgraph ADM["Administrador"]
        I(["Inicio"]) --> R1["Elige reporte o indicador y rango"]
        R5["Exporta a Excel"]
    end
    subgraph SIS["Sistema"]
        R2{"¿Rango válido?"}
        R3{"¿Hay datos?"}
        R4["Tablas con totales o indicadores según la fórmula del D02"]
        R6["Muestra sin datos, no cero"]
        R7["xlsx con fechas y números, mismos filtros"]
    end
    R1 --> R2
    R2 -- no --> R1
    R2 -- sí --> R3
    R3 -- no --> R6
    R3 -- sí --> R4 --> R5 --> R7 --> F(["Fin"])
    R6 -. exportar .-> R7
```
