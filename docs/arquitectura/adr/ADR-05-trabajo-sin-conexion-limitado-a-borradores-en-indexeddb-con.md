# ADR-05 · Trabajo sin conexión limitado a borradores en IndexedDB con envío idempotente por uuid_cliente

> Copia fiel del D06 §14. Índice: [README.md](README.md).

| **Estado**                 | Aceptada                                                                                                                                                                                                |
|----------------------------|---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| **Contexto**               | Starlink tiene cortes y un pedido no se puede perder ni duplicar (C01, RF08, RNF06).                                                                                                                    |
| **Decisión**               | Solo los pedidos nuevos se guardan sin conexión, en IndexedDB, con uuid_cliente; el envío se repite al volver la señal (Background Sync o al abrir la app) y el servidor responde de forma idempotente. |
| **Alternativas evaluadas** | Sincronización completa de datos sin conexión (por ejemplo, PouchDB y CouchDB): conflictos difíciles de resolver y cambio de base de datos. Sin trabajo sin conexión: incumple RF08.                    |
| **Consecuencias**          | Lógica sencilla y segura; las demás operaciones exigen conexión y la interfaz debe indicarlo.                                                                                                           |
| **Requerimientos**         | RNF06, RNF01                                                                                                                                                                                            |
| **Historias**              | HU02                                                                                                                                                                                                    |
