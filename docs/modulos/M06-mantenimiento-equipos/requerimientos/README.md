# M06 · Requerimientos

| RF | Texto | Prioridad |
|---|---|---|
| [RF32](RF32.md) | El sistema deberá permitir al Personal de Unidad Minera reportar la falla de un equipo con falla observada, posible causa, fecha, indicación de si detiene la operación y fotografía opcional, y generar una orden de mantenimiento con código MAN-AAAA-NNNNN. | Esencial |
| [RF33](RF33.md) | El sistema deberá permitir registrar equipos con tipo, marca, modelo y código interno o serie, y registrar nuevos equipos al momento de reportar la falla. | Esencial |
| [RF34](RF34.md) | El sistema deberá gestionar los estados de la orden de mantenimiento (REPORTADO, EN_TRASLADO_A_OFICINA, EN_OFICINA, EN_TALLER, EN_ALMACEN, EN_TRASLADO_A_MINA, EN_OPERACION y DADO_DE_BAJA), registrando en cada cambio fecha, hora, usuario y comentario. | Esencial |
| [RF35](RF35.md) | El sistema deberá permitir registrar como responsable del traslado, de la entrega al taller o del recojo tanto a un usuario como a un tercero indicado por su nombre, por encargo de un usuario. | Esencial |
| [RF36](RF36.md) | El sistema deberá permitir incluir equipos en los despachos hacia la oficina y hacia la unidad minera, y actualizar automáticamente el estado de la orden correspondiente. | Esencial |
| [RF37](RF37.md) | El sistema deberá permitir registrar talleres (nombre y teléfono) y asociar un taller a cada orden al pasar al estado EN_TALLER. | Esencial |
| [RF38](RF38.md) | El sistema deberá permitir registrar la baja de un equipo sin reparación posible, con motivo y responsable, y cerrar la orden. | Esencial |
| [RF39](RF39.md) | El sistema deberá calcular, a partir del historial de estados, el tiempo total fuera de operación y el tiempo de cada etapa (traslado hacia la oficina, espera en la oficina, taller, almacén y traslado hacia la unidad minera). | Esencial |
| [RF40](RF40.md) | El sistema deberá permitir consultar la ubicación y el estado actuales de cada equipo en mantenimiento. | Esencial |

Además: [no funcionales](no-funcionales.md) y [reglas de negocio](reglas-negocio.md).
