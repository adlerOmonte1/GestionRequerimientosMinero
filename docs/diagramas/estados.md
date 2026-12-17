# Máquinas de estado

Transcripción a Mermaid de las tablas del D03 §8, para que la IA las lea como texto. Las transiciones que no estén aquí se rechazan con TransicionNoPermitida (409), D08 §3.2. Si este archivo y el D03 difieren, manda el D03.

## Estados del ítem (D03 §8.1, D08 figura 14)

```mermaid
stateDiagram-v2
    [*] --> REGISTRADO
    REGISTRADO --> EN_CONSULTA : Consultar
    EN_CONSULTA --> REGISTRADO : La unidad minera responde
    REGISTRADO --> POR_COMPRAR : Comprar
    REGISTRADO --> EN_ALMACEN : Stock de almacén
    REGISTRADO --> POSTERGADO : Postergar
    REGISTRADO --> NO_ENVIADO : No enviar
    POSTERGADO --> REGISTRADO : Llega la fecha prevista
    NO_ENVIADO --> REGISTRADO : Reevaluar
    POR_COMPRAR --> EN_ALMACEN : Marcar como comprado
    POR_COMPRAR --> POSTERGADO : No se consiguió hoy
    POR_COMPRAR --> NO_ENVIADO : No se consigue
    POR_COMPRAR --> REGISTRADO : Revertir la decisión (RN25)
    EN_ALMACEN --> REGISTRADO : Revertir la decisión (RN25)
    POSTERGADO --> REGISTRADO : Revertir la decisión (RN25)
    EN_ALMACEN --> DESPACHADO : Incluir en un despacho hacia la unidad minera (RN23)
    DESPACHADO --> EN_ALMACEN : Anulación del despacho (RF54)
    DESPACHADO --> RECIBIDO : Recepción conforme
    DESPACHADO --> RECIBIDO_CON_OBSERVACION : Recepción dañada o diferente
    DESPACHADO --> FALTANTE : No llegó o llegó incompleto (RN24)
    FALTANTE --> REGISTRADO : Se decide de nuevo
    REGISTRADO --> ANULADO : Anular el ítem (RN11)
    EN_CONSULTA --> ANULADO : Anular el ítem (RN11)
    POR_COMPRAR --> ANULADO : Anular el ítem (RN11)
    EN_ALMACEN --> ANULADO : Anular el ítem (RN11)
    POSTERGADO --> ANULADO : Anular el ítem (RN11)
    FALTANTE --> ANULADO : Anular el ítem (RN11)
    RECIBIDO --> [*]
    RECIBIDO_CON_OBSERVACION --> [*]
    NO_ENVIADO --> [*]
    ANULADO --> [*]
```

Transición especial, que no se dibuja como flecha: REGISTRADO → Dos líneas, cada una con su decisión: Parcial (RN06) (RN06).

| Origen | Destino | Evento | Quién |
|---|---|---|---|
| REGISTRADO | EN_CONSULTA | Consultar | Personal de Oficina |
| EN_CONSULTA | REGISTRADO | La unidad minera responde | Personal de Unidad Minera |
| REGISTRADO | POR_COMPRAR | Comprar | Personal de Oficina |
| REGISTRADO | EN_ALMACEN | Stock de almacén | Personal de Oficina |
| REGISTRADO | POSTERGADO | Postergar | Personal de Oficina |
| REGISTRADO | NO_ENVIADO | No enviar | Personal de Oficina |
| POSTERGADO | REGISTRADO | Llega la fecha prevista | Sistema |
| NO_ENVIADO | REGISTRADO | Reevaluar | Personal de Oficina |
| REGISTRADO | Dos líneas, cada una con su decisión | Parcial (RN06) | Personal de Oficina |
| POR_COMPRAR | EN_ALMACEN | Marcar como comprado | Personal de Oficina |
| POR_COMPRAR | POSTERGADO | No se consiguió hoy | Personal de Oficina |
| POR_COMPRAR | NO_ENVIADO | No se consigue | Personal de Oficina |
| POR_COMPRAR, EN_ALMACEN o POSTERGADO | REGISTRADO | Revertir la decisión (RN25) | Personal de Oficina |
| EN_ALMACEN | DESPACHADO | Incluir en un despacho hacia la unidad minera (RN23) | Personal de Oficina |
| DESPACHADO | EN_ALMACEN | Anulación del despacho (RF54) | Quien registró el despacho, Personal de Oficina o Administrador |
| DESPACHADO | RECIBIDO | Recepción conforme | Personal de Unidad Minera |
| DESPACHADO | RECIBIDO_CON_OBSERVACION | Recepción dañada o diferente | Personal de Unidad Minera |
| DESPACHADO | FALTANTE | No llegó o llegó incompleto (RN24) | Personal de Unidad Minera |
| FALTANTE | REGISTRADO | Se decide de nuevo | Personal de Oficina |
| REGISTRADO, EN_CONSULTA, POR_COMPRAR, EN_ALMACEN, POSTERGADO o FALTANTE | ANULADO | Anular el ítem (RN11) | Solicitante, quien registró el pedido o Administrador |

Diagrama original: ![Estados del ítem](../expediente/img/D08/figura-14-diagrama-de-estados-del-item-del-pedido.png)

## Estado calculado del pedido (D03 §8.3, D08 figura 15)

El estado del pedido no se registra a mano (RN02). Se recalcula cada vez que cambia la lectura o el estado de un ítem, y toma el primer estado cuya condición se cumple, en este orden:

| Orden | Estado | Condición |
|---|---|---|
| 1 | ANULADO | El pedido fue anulado (RN11) o todos sus ítems están ANULADO. |
| 2 | CERRADO | Todos los ítems no anulados están en estado final: RECIBIDO, RECIBIDO_CON_OBSERVACION (sin reposición pendiente) o NO_ENVIADO. |
| 3 | RECIBIDO_CON_PENDIENTES | Se registró al menos una recepción de sus ítems y quedan ítems sin estado final (faltantes, reposiciones, reevaluados o aún por enviar). |
| 4 | DESPACHADO | No hay recepciones registradas y todos los ítems sin estado final están DESPACHADO. |
| 5 | DESPACHO_PARCIAL | No hay recepciones registradas, al menos un ítem está DESPACHADO y otros siguen en la oficina. |
| 6 | EN_ATENCION | Al menos un ítem tiene una decisión de atención (estado distinto de REGISTRADO) y ninguno se ha despachado. |
| 7 | LEIDO | Un colaborador de la oficina leyó el pedido y todos sus ítems están REGISTRADO. |
| 8 | ENVIADO | El pedido llegó al servidor y nadie de la oficina lo ha leído. |

```mermaid
flowchart TD
    C0{"¿ANULADO?"} -- sí --> E0["ANULADO"]
    C0 -- no --> C1
    C1{"¿CERRADO?"} -- sí --> E1["CERRADO"]
    C1 -- no --> C2
    C2{"¿RECIBIDO_CON_PENDIENTES?"} -- sí --> E2["RECIBIDO_CON_PENDIENTES"]
    C2 -- no --> C3
    C3{"¿DESPACHADO?"} -- sí --> E3["DESPACHADO"]
    C3 -- no --> C4
    C4{"¿DESPACHO_PARCIAL?"} -- sí --> E4["DESPACHO_PARCIAL"]
    C4 -- no --> C5
    C5{"¿EN_ATENCION?"} -- sí --> E5["EN_ATENCION"]
    C5 -- no --> C6
    C6{"¿LEIDO?"} -- sí --> E6["LEIDO"]
    C6 -- no --> C7
    C7{"¿ENVIADO?"} -- sí --> E7["ENVIADO"]
```

El flujo solo muestra el orden de evaluación; la condición exacta de cada estado es la de la tabla.

Diagrama original: ![Estado del pedido](../expediente/img/D08/figura-15-diagrama-de-estados-del-pedido-estado-calculado-a.png)

## Estados del despacho (D03 §8.4, D08 figura 17)

```mermaid
stateDiagram-v2
    [*] --> EN_TRANSITO : registrar despacho
    EN_TRANSITO --> RECIBIDO : todas las recepciones registradas
    EN_TRANSITO --> ANULADO : anular con motivo antes de cualquier recepción (RF54)
    RECIBIDO --> [*]
    ANULADO --> [*]
```

| Estado | Descripción |
|---|---|
| EN_TRANSITO | Estado inicial al registrarse; la carga está en camino. Su fecha y hora de salida pueden ajustarse hasta la primera recepción |
| RECIBIDO | Todos sus ítems y equipos tienen recepción registrada en la sede de destino; la fecha de llegada es la de su primera recepción |
| ANULADO | Anulado con motivo antes de cualquier recepción (RF54); conserva su código, que no se reutiliza |

Diagrama original: ![Estados del despacho](../expediente/img/D08/figura-17-diagrama-de-estados-del-despacho.png)

## Estados de la orden de mantenimiento (D03 §8.2, D08 figura 16)

```mermaid
stateDiagram-v2
    [*] --> REPORTADO : Reporte de la falla
    REPORTADO --> EN_OPERACION : Falla resuelta en la unidad minera, sin traslado (comentario obligatorio)
    REPORTADO --> EN_TRASLADO_A_OFICINA : Despacho hacia la oficina
    EN_TRASLADO_A_OFICINA --> EN_OFICINA : Recepción del equipo
    EN_TRASLADO_A_OFICINA --> REPORTADO : Anulación del despacho (RF54)
    EN_OFICINA --> EN_TALLER : Entrega al taller
    EN_OFICINA --> EN_ALMACEN : No requiere taller (comentario obligatorio)
    EN_OFICINA --> DADO_DE_BAJA : Baja sin pasar por el taller
    EN_TALLER --> EN_ALMACEN : Recojo del equipo reparado
    EN_TALLER --> DADO_DE_BAJA : Equipo sin reparación posible
    EN_ALMACEN --> EN_TRASLADO_A_MINA : Despacho hacia la unidad minera
    EN_TRASLADO_A_MINA --> EN_ALMACEN : Anulación del despacho (RF54)
    EN_TRASLADO_A_MINA --> EN_OPERACION : Recepción del equipo
    EN_OPERACION --> [*]
    DADO_DE_BAJA --> [*]
```

| Origen | Destino | Evento | Quién |
|---|---|---|---|
| (inicio) | REPORTADO | Reporte de la falla | Personal de Unidad Minera |
| REPORTADO | EN_OPERACION | Falla resuelta en la unidad minera, sin traslado (comentario obligatorio) | Personal de Unidad Minera |
| REPORTADO | EN_TRASLADO_A_OFICINA | Despacho hacia la oficina | Personal de Oficina o de Unidad Minera |
| EN_TRASLADO_A_OFICINA | EN_OFICINA | Recepción del equipo | Personal de Oficina |
| EN_TRASLADO_A_OFICINA | REPORTADO | Anulación del despacho (RF54) | Quien registró el despacho, Personal de Oficina o Administrador |
| EN_OFICINA | EN_TALLER | Entrega al taller | Personal de Oficina |
| EN_OFICINA | EN_ALMACEN | No requiere taller (comentario obligatorio) | Personal de Oficina |
| EN_OFICINA | DADO_DE_BAJA | Baja sin pasar por el taller | Personal de Oficina |
| EN_TALLER | EN_ALMACEN | Recojo del equipo reparado | Personal de Oficina |
| EN_TALLER | DADO_DE_BAJA | Equipo sin reparación posible | Personal de Oficina |
| EN_ALMACEN | EN_TRASLADO_A_MINA | Despacho hacia la unidad minera | Personal de Oficina |
| EN_TRASLADO_A_MINA | EN_ALMACEN | Anulación del despacho (RF54) | Personal de Oficina o Administrador |
| EN_TRASLADO_A_MINA | EN_OPERACION | Recepción del equipo | Personal de Unidad Minera |

Diagrama original: ![Estados de la orden](../expediente/img/D08/figura-16-diagrama-de-estados-de-la-orden-de-mantenimiento.png)

