# M02 · Registro de pedidos · Diagrama de actividad

Registro de pedidos en la unidad minera: el recorrido completo del módulo, con un carril por participante. El detalle de cada paso está en los [diagramas de secuencia](README.md#secuencia-un-diagrama-por-caso-de-uso).

```mermaid
flowchart TD
    subgraph MINA["Personal de Unidad Minera"]
        I(["Inicio"]) --> P1["Completa cabecera e ítems"]
        P1 --> P2{"¿Datos completos?"}
        P2 -- no --> P1
        P5["Edita o descarta el borrador"]
        P9["Responde la consulta"]
        P10["Corrige, agrega o anula ítems"]
    end
    subgraph DISP["Dispositivo"]
        P3{"¿Hay conexión?"}
        P4["Guarda borrador en IndexedDB con uuid_cliente"]
        P6["Reenvía al volver la conexión"]
    end
    subgraph SIS["Sistema"]
        P7["Registra PED-AAAA-NNNNN en ENVIADO sin duplicar por uuid_cliente"]
        P8["Avisa a la oficina"]
    end
    subgraph OFI["Personal de Oficina"]
        O1["Registra a nombre del solicitante"]
        O2["Pregunta por un ítem"]
    end
    P2 -- sí --> P3
    P3 -- no --> P4 --> P5 --> P6 --> P7
    P3 -- sí --> P7 --> P8 --> F(["Fin"])
    O1 --> P7
    P8 -.-> O2 -.-> P9 --> P8
    P8 -. antes de la lectura o del despacho .-> P10 --> P7
```
