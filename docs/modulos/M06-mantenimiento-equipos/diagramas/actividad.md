# M06 · Mantenimiento de equipos · Diagrama de actividad

Mantenimiento de equipos: el recorrido completo del módulo, con un carril por participante. El detalle de cada paso está en los [diagramas de secuencia](README.md#secuencia-un-diagrama-por-caso-de-uso).

```mermaid
flowchart TD
    subgraph MINA["Personal de Unidad Minera"]
        I(["Falla del equipo"]) --> M1["Reporta la falla"]
        M2{"¿Se resuelve en la mina?"}
        M9["Confirma la recepción del equipo"]
    end
    subgraph SIS["Sistema"]
        M0{"¿Orden abierta o equipo de baja?"}
        M3["MAN-AAAA-NNNNN REPORTADO, avisa a la oficina"]
        M10["Calcula tiempos por etapa"]
    end
    subgraph OFI["Personal de Oficina"]
        M4["Incluye el equipo en un despacho a la oficina"]
        M5["EN_OFICINA"]
        M6{"¿Requiere taller?"}
        M7["EN_TALLER con taller y responsable"]
        M8["EN_ALMACEN, despacha a la mina"]
        MB["Da de baja: DADO_DE_BAJA"]
    end
    M1 --> M0
    M0 -- sí --> X(["Rechazado"])
    M0 -- no --> M3 --> M2
    M2 -- sí --> OP(["EN_OPERACION, cierra"])
    M2 -- no --> M4 --> M5 --> M6
    M6 -- no --> M8
    M6 -- sí --> M7 --> M8
    M5 & M7 -. sin reparación .-> MB --> C(["Cerrada"])
    M8 --> M9 --> OP
    OP --> M10
    C --> M10
```
