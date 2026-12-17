# ADR-14 · Respaldo diario con pg_dump, copia cifrada fuera del servidor y prueba de restauración

> Copia fiel del D06 §14. Índice: [README.md](README.md).

| **Estado**                 | Propuesta – pendiente de confirmar por el usuario                                                                                                                                                                       |
|----------------------------|-------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| **Contexto**               | Se exige respaldo diario restaurable y el servidor es un punto único de falla (RNF07).                                                                                                                                  |
| **Decisión**               | pg_dump diario a las 02:00, copia local de 7 días y copia cifrada con rclone en una carpeta de Google Drive de la empresa (gratuito hasta 15 GB); restauración de prueba mensual. Destino pendiente de confirmar.       |
| **Alternativas evaluadas** | Respaldos del proveedor (20 % a 30 % adicional al precio del servidor): útiles, pero quedan en el mismo proveedor. Almacenamiento de objetos (por ejemplo, Backblaze B2 o S3): bajo costo, otra cuenta que administrar. |
| **Consecuencias**          | Recuperación ante falla del servidor; la empresa debe cuidar la cuenta de Google Drive donde quedan las copias.                                                                                                         |
| **Requerimientos**         | RNF07                                                                                                                                                                                                                   |
| **Historias**              | HT03                                                                                                                                                                                                                    |
