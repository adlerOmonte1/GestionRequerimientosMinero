# ADR-16 · Fotos comprimidas en el navegador y guardadas en un volumen del servidor

> Copia fiel del D06 §14. Índice: [README.md](README.md).

| **Estado**                 | Aceptada                                                                                                                                                                     |
|----------------------------|------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| **Contexto**               | Las fotos ayudan a identificar ítems y fallas, pero la señal es limitada (RNF05) y se decidió guardarlas en el mismo servidor.                                               |
| **Decisión**               | La SPA reduce cada foto a 1 MB o menos antes de enviarla; el servidor valida el tipo y el tamaño y la guarda en el volumen media, entregándola solo a usuarios autenticados. |
| **Alternativas evaluadas** | Almacenamiento de objetos externo: otra cuenta y costo. Guardar la imagen en la base de datos: respaldos pesados.                                                            |
| **Consecuencias**          | Menos datos móviles; el disco del servidor debe vigilarse.                                                                                                                   |
| **Requerimientos**         | RNF05                                                                                                                                                                        |
| **Historias**              | HU02, HU06, HU07                                                                                                                                                             |
