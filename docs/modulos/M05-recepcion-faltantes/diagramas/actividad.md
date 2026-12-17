# M05 · Recepción y faltantes · Diagrama de actividad

Recepción y faltantes: el recorrido completo del módulo, con un carril por participante. El detalle de cada paso está en los [diagramas de secuencia](README.md#secuencia-un-diagrama-por-caso-de-uso).

```mermaid
flowchart TD
    subgraph DEST["Sede de destino"]
        I(["Llega el despacho"]) --> R1{"¿Todo conforme?"}
        R2["Registra cantidad y estado por ítem"]
        R6["Pide reposición del ítem observado"]
    end
    subgraph SIS["Sistema"]
        R3["RECIBIDO"]
        R4["Divide: recibido + FALTANTE ligado"]
        R5["RECIBIDO_CON_OBSERVACION"]
        R7["Nuevo ítem REGISTRADO ligado al original"]
        R8{"¿Último ítem del despacho?"}
        R9["Despacho RECIBIDO"]
        R10["Recalcula pedidos, CERRADO si todo es final"]
    end
    subgraph OFI["Personal de Oficina"]
        R11["Faltante vuelve a la bandeja y decide de nuevo"]
    end
    R1 -- sí --> R3
    R1 -- no --> R2
    R2 -- conforme --> R3
    R2 -- llegó menos --> R4 --> R11
    R2 -- "dañado o diferente" --> R5 -.-> R6 --> R7 --> R11
    R3 & R4 & R5 --> R8
    R8 -- sí --> R9 --> R10
    R8 -- no --> R10
    R10 --> F(["Fin"])
```
