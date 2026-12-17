# M08 · Auditoría e historial · Diagrama de actividad

Auditoría e historial: el recorrido completo del módulo, con un carril por participante. El detalle de cada paso está en los [diagramas de secuencia](README.md#secuencia-un-diagrama-por-caso-de-uso).

```mermaid
flowchart TD
    subgraph SIS["Sistema"]
        A(["Operación de un caso de uso"]) --> A1["Publica el evento"]
        A1 --> A2["INSERT en evento_auditoria en la misma transacción"]
        A3{"¿La operación terminó bien?"}
        A4["COMMIT: queda el registro"]
        A5["ROLLBACK: no queda rastro de un cambio que no ocurrió"]
    end
    subgraph USR["Usuario del sistema"]
        H1["Consulta la línea de tiempo"]
        H2["Busca y filtra pedidos, despachos y órdenes"]
    end
    subgraph ADM["Administrador"]
        Q1["Filtra la auditoría por usuario, fechas y acción"]
        Q2["Ve valores anterior y posterior"]
    end
    A2 --> A3
    A3 -- sí --> A4
    A3 -- no --> A5
    A4 --> H1 & H2 & Q1
    Q1 --> Q2
```
