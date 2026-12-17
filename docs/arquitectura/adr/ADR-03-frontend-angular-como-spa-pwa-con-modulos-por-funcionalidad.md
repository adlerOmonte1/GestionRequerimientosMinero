# ADR-03 · Frontend Angular como SPA/PWA con módulos por funcionalidad y carga diferida

> Copia fiel del D06 §14. Índice: [README.md](README.md).

| **Estado**                 | Aceptada                                                                                                                                                                                                                |
|----------------------------|-------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| **Contexto**               | Los usuarios de mina usan Android con señal limitada y los de oficina iPhone y PC (C02). Se requiere instalar la aplicación y recibir push sin tiendas de aplicaciones.                                                 |
| **Decisión**               | Angular en su versión estable vigente al iniciar el Sprint 0, como PWA; módulos de funcionalidad con carga diferida, componentes de presentación, formularios reactivos, guards, interceptores y un servicio CRUD base. |
| **Alternativas evaluadas** | Aplicación nativa: dos códigos y publicación en tiendas. React o Vue: viables, pero la decisión del D01 es Angular.                                                                                                     |
| **Consecuencias**          | Una sola base de código para todos los dispositivos; en iPhone las notificaciones dependen de instalar la PWA (C07).                                                                                                    |
| **Requerimientos**         | RNF01, 02, 04, 14                                                                                                                                                                                                       |
| **Historias**              | HU02–HU10                                                                                                                                                                                                               |
