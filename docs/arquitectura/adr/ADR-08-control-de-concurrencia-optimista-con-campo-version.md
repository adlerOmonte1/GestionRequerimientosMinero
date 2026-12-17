# ADR-08 · Control de concurrencia optimista con campo version

> Copia fiel del D06 §14. Índice: [README.md](README.md).

| **Estado**                 | Aceptada                                                                                                                                                                                   |
|----------------------------|--------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| **Contexto**               | Dos usuarios de oficina pueden atender el mismo pedido o despacho a la vez (RN22, CG4).                                                                                                    |
| **Decisión**               | Las entidades editables tienen un campo version; la API compara la versión recibida, rechaza con 409 si cambió y el frontend recarga el registro. Los correlativos usan SELECT FOR UPDATE. |
| **Alternativas evaluadas** | Bloqueo pesimista mientras se edita: bloqueos colgados si el usuario cierra la pantalla. Último en guardar gana: pérdida silenciosa de decisiones.                                         |
| **Consecuencias**          | Sin bloqueos largos; el usuario debe repetir su cambio en el caso poco frecuente de conflicto.                                                                                             |
| **Requerimientos**         | RNF06, RNF19                                                                                                                                                                               |
| **Historias**              | HU04, HU05                                                                                                                                                                                 |
