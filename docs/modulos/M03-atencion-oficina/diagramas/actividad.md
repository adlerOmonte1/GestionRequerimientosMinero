# M03 · Atención en la oficina · Diagrama de actividad

Atención de los ítems en la oficina: el recorrido completo del módulo, con un carril por participante. El detalle de cada paso está en los [diagramas de secuencia](README.md#secuencia-un-diagrama-por-caso-de-uso).

```mermaid
flowchart TD
    subgraph OFI["Personal de Oficina"]
        I(["Inicio"]) --> B["Abre la bandeja de pendientes"]
        B --> L["Abre el pedido"]
        D{"Decisión por ítem"}
        R["Asigna responsables"]
        C["Marca comprado y registra el monto"]
        RV["Revierte o reevalúa con comentario"]
    end
    subgraph SIS["Sistema"]
        LE["Registra la lectura, ENVIADO pasa a LEIDO"]
        PC["POR_COMPRAR"]
        EA["EN_ALMACEN"]
        DV["Divide en dos líneas ligadas"]
        EC["EN_CONSULTA, avisa a la mina"]
        PO["POSTERGADO hasta la fecha prevista"]
        NE["NO_ENVIADO, avisa a la mina"]
        CE["Recalcula el estado del pedido"]
    end
    L --> LE --> D
    D -- Comprar --> PC --> R --> C --> EA
    D -- Stock --> EA
    D -- Parcial --> DV --> D
    D -- Consultar --> EC
    D -- Postergar --> PO
    D -- No enviar --> NE
    EA --> CE
    EC & PO & NE --> CE
    PC & EA & PO & NE -.-> RV -.-> D
    CE --> F(["Listo para despacho"])
```
