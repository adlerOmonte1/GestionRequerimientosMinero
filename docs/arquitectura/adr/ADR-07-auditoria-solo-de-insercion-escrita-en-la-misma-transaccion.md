# ADR-07 · Auditoría solo de inserción, escrita en la misma transacción y protegida en la base

> Copia fiel del D06 §14. Índice: [README.md](README.md).

| **Estado**                 | Aceptada                                                                                                                                                                                         |
|----------------------------|--------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| **Contexto**               | Ningún usuario debe poder alterar el historial (RNF12, HT02).                                                                                                                                    |
| **Decisión**               | Cada caso de uso inserta en evento_auditoria dentro de su transacción; el usuario de base de datos de la aplicación no tiene UPDATE ni DELETE sobre esa tabla; un disparador rechaza cambios.    |
| **Alternativas evaluadas** | Bibliotecas de historial automático (django-simple-history): guardan cambios de campos pero no el motivo de negocio y permiten borrarlos. Registro en archivos: no consultable desde el sistema. |
| **Consecuencias**          | Historial confiable y consultable (RF47); la tabla crece sin límite y requiere índices por fecha y entidad.                                                                                      |
| **Requerimientos**         | RNF12                                                                                                                                                                                            |
| **Historias**              | HU09                                                                                                                                                                                             |
