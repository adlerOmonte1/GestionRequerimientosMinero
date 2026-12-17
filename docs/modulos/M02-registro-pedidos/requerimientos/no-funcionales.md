# M02 · Requerimientos no funcionales que citan sus criterios

Los RNF son de todo el sistema (lista completa en [docs/arquitectura/calidad/requerimientos-no-funcionales.md](../../../arquitectura/calidad/requerimientos-no-funcionales.md)). Aquí están los que los criterios o los RF de este módulo citan por su código.

| RNF | Categoría | Texto (D03) | Verificación |
|---|---|---|---|
| RNF01 | Usabilidad | El registro de un pedido de cinco ítems deberá poder completarse en menos de tres minutos por un usuario con capacitación básica. | Se medirá con usuarios de la unidad minera sobre los prototipos (D05) y sobre el sistema. |
| RNF05 | Rendimiento y eficiencia | La aplicación deberá minimizar el volumen de datos transferido: paginación de listados, imágenes comprimidas en el dispositivo antes de su envío (hasta 1 MB por imagen) y respuestas de la API acotadas. | Conexión satelital compartida. |
| RNF06 | Fiabilidad y disponibilidad | Ningún pedido registrado, incluso sin conexión, deberá perderse ni duplicarse; cada pedido llevará un identificador único generado en el dispositivo. | Problema P6. |
