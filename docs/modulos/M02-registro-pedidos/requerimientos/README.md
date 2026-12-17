# M02 · Requerimientos

| RF | Texto | Prioridad |
|---|---|---|
| [RF05](RF05.md) | El sistema deberá permitir al Personal de Unidad Minera registrar un pedido con tipo (regular, semanal de víveres o urgente), fecha en que se necesita, frente o área, motivo de urgencia y observación general, y asignarle un código único PED-AAAA-NNNNN. | Esencial |
| [RF06](RF06.md) | El sistema deberá permitir registrar en un pedido uno o más ítems, cada uno con descripción, cantidad y unidad de medida obligatorias, y con categoría, finalidad de uso, fotografía, observación y detalles opcionales (marca, medida o especificación, equipo de destino, reemplazo de un artículo malogrado y condición de perecible). | Esencial |
| [RF07](RF07.md) | El sistema deberá sugerir descripciones del catálogo a medida que el usuario escribe la descripción de un ítem. | Importante |
| [RF08](RF08.md) | El sistema deberá conservar como borrador, en el dispositivo del usuario, el pedido que no pueda enviarse por falta de conexión, y enviarlo automáticamente al restablecerse la conexión (o, si el navegador no permite el envío en segundo plano, al abrir nuevamente la aplicación con conexión), sin generar pedidos duplicados. | Esencial |
| [RF09](RF09.md) | El sistema deberá permitir al Personal de Oficina registrar un pedido a nombre del solicitante cuando este llegue por otro canal (llamada telefónica o mensajería instantánea), indicando el canal de origen. | Esencial |
| [RF10](RF10.md) | El sistema deberá permitir al solicitante corregir un ítem mientras esté en estado REGISTRADO y ningún colaborador de la oficina haya leído el pedido; después de la lectura, solo podrá agregar ítems nuevos al pedido, mientras no esté cerrado ni anulado, o anular ítems (RF11). | Importante |
| [RF11](RF11.md) | El sistema deberá permitir al solicitante, al usuario que registró el pedido y al Administrador anular, con motivo, un ítem que aún no se haya despachado o que esté FALTANTE, y un pedido completo mientras ninguno de sus ítems se haya despachado. | Esencial |
| [RF12](RF12.md) | El sistema deberá permitir al Personal de Unidad Minera responder, dentro del mismo pedido, las consultas formuladas por la oficina sobre un ítem. | Esencial |
| [RF13](RF13.md) | El sistema deberá permitir consultar los pedidos con el estado de cada ítem y su línea de tiempo: el Personal de Unidad Minera, todos los pedidos de la unidad minera; el Personal de Oficina y el Administrador, todos los pedidos. | Esencial |

Además: [no funcionales](no-funcionales.md) y [reglas de negocio](reglas-negocio.md).
