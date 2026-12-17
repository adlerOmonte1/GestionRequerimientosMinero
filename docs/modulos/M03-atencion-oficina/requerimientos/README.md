# M03 · Requerimientos

| RF | Texto | Prioridad |
|---|---|---|
| [RF14](RF14.md) | El sistema deberá mostrar al Personal de Oficina una bandeja de pendientes con los pedidos nuevos o sin leer, los ítems sin decisión (incluidas las consultas ya respondidas), los ítems en consulta, los postergados cuya fecha llegó y los faltantes por resolver. | Esencial |
| [RF15](RF15.md) | El sistema deberá registrar la lectura de cada pedido (quién y cuándo) y mostrarla a todos los usuarios de oficina. | Esencial |
| [RF16](RF16.md) | El sistema deberá permitir al Personal de Oficina decidir la atención de cada ítem entre las opciones Comprar, Stock de almacén, Parcial, Reemplazo, Postergar, Consultar y No enviar, exigiendo en cada una el dato obligatorio correspondiente. | Esencial |
| [RF17](RF17.md) | El sistema deberá permitir asignar uno o varios responsables de compra o de separación a un ítem, y reasignarlos registrando quién y cuándo. | Esencial |
| [RF18](RF18.md) | El sistema deberá permitir marcar un ítem como comprado, registrando fecha y hora (automáticas y editables) y, de forma opcional, el proveedor. | Esencial |
| [RF19](RF19.md) | El sistema deberá dividir un ítem atendido de forma parcial en dos líneas ligadas al ítem original, cada una con su propia decisión y estado. | Esencial |
| [RF20](RF20.md) | El sistema deberá permitir marcar un ítem como No enviado con un motivo de una lista y un comentario, mostrarlo en una Bandeja de no enviados y permitir reevaluarlo en cualquier momento, con comentario obligatorio, para devolverlo al estado REGISTRADO; si el pedido estaba cerrado, la reevaluación lo reabre. | Esencial |
| [RF21](RF21.md) | El sistema deberá permitir postergar un ítem con motivo y fecha prevista, y hacerlo reaparecer en la bandeja de pendientes en esa fecha. | Esencial |
| [RF22](RF22.md) | ~~El sistema deberá permitir registrar el monto de lo comprado en cada ítem.~~ **Retirado (17/12/2026)** | Deseable |
| [RF23](RF23.md) | El sistema deberá calcular automáticamente el estado del pedido a partir de los estados de sus ítems, según las reglas del numeral 8.3, y mostrar un resumen de ítems por estado. | Esencial |

Además: [no funcionales](no-funcionales.md) y [reglas de negocio](reglas-negocio.md).
