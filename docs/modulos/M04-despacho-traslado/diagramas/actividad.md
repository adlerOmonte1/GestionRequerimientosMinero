# M04 · Despacho y traslado · Diagrama de actividad

Despacho y traslado: el recorrido completo del módulo, con un carril por participante. El detalle de cada paso está en los [diagramas de secuencia](README.md#secuencia-un-diagrama-por-caso-de-uso).

```mermaid
flowchart TD
    subgraph OFI["Personal de Oficina o de Unidad Minera"]
        I(["Inicio"]) --> S1["Elige sentido, vehículo y conductor"]
        S2["Elige ítems EN_ALMACEN, equipos y cantidades"]
        S3{"¿Lleva carga?"}
        S4["Indica el motivo del despacho sin carga"]
        S8["Imprime la guía A4"]
        S9{"¿Hay que anular?"}
    end
    subgraph SIS["Sistema"]
        S5{"¿Cantidades válidas?"}
        S6["Divide las líneas enviadas en parte"]
        S7["Crea DES-AAAA-NNNNN EN_TRANSITO, ítems DESPACHADO, órdenes en traslado"]
        S10["ANULADO, ítems a EN_ALMACEN, equipos al estado previo"]
        S11["Recalcula cada pedido y avisa a destino"]
    end
    S1 --> S2 --> S3
    S3 -- no --> S4 --> S7
    S3 -- sí --> S5
    S5 -- no --> S2
    S5 -- sí --> S6 --> S7 --> S11 --> S8 --> S9
    S9 -- "sí, sin recepciones" --> S10 --> S11
    S9 -- no --> F(["Espera la recepción"])
```
