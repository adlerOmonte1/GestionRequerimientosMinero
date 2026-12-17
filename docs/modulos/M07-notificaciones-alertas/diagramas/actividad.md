# M07 · Notificaciones y alertas · Diagrama de actividad

Notificaciones y alertas: el recorrido completo del módulo, con un carril por participante. El detalle de cada paso está en los [diagramas de secuencia](README.md#secuencia-un-diagrama-por-caso-de-uso).

```mermaid
flowchart TD
    subgraph SIS["Sistema"]
        E(["Evento de un caso de uso"]) --> N1["Resuelve destinatarios sin incluir al autor"]
        N2["Guarda en la bandeja interna"]
        N3{"¿Tiene suscripción push?"}
        N4["Envía Web Push después del COMMIT"]
    end
    subgraph CRON["cron"]
        C1(["Cada pocos minutos"]) --> C2{"¿Pedido sin leer o con ítems sin decisión pasado el plazo?"}
        C3{"¿Ya se alertó esta condición?"}
    end
    subgraph USR["Usuario"]
        U1["Ve el aviso o el contador"]
        U2["Abre el registro y queda leída"]
    end
    N1 --> N2 --> N3
    N3 -- sí --> N4 --> U1
    N3 -- no --> U1
    U1 --> U2 --> F(["Fin"])
    C2 -- no --> F2(["Sin alerta"])
    C2 -- sí --> C3
    C3 -- sí --> F2
    C3 -- no --> N1
```
