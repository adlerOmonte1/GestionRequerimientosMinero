# M08 · Requerimientos no funcionales que citan sus criterios

Los RNF son de todo el sistema (lista completa en [docs/arquitectura/calidad/requerimientos-no-funcionales.md](../../../arquitectura/calidad/requerimientos-no-funcionales.md)). Aquí están los que los criterios o los RF de este módulo citan por su código.

| RNF | Categoría | Texto (D03) | Verificación |
|---|---|---|---|
| RNF05 | Rendimiento y eficiencia | La aplicación deberá minimizar el volumen de datos transferido: paginación de listados, imágenes comprimidas en el dispositivo antes de su envío (hasta 1 MB por imagen) y respuestas de la API acotadas. | Conexión satelital compartida. |
| RNF12 | Seguridad | La auditoría deberá ser de solo inserción: ningún usuario, incluido el Administrador, podrá modificarla ni eliminarla. | Problema P7. |
