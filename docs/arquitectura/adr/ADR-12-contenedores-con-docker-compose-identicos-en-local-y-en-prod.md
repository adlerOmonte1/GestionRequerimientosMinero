# ADR-12 · Contenedores con Docker Compose idénticos en local y en producción

> Copia del D06 §14, con su estado al 17/12/2026. Índice: [README.md](README.md).

| **Estado**                 | Aceptada (17/12/2026) |
|----------------------------|------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| **Contexto**               | El mismo código debe correr en local y en la nube cambiando solo variables de entorno (RNF16).                                                                         |
| **Decisión**               | Imágenes Docker para nginx, web, tareas y db, definidas en docker-compose.yml; un archivo .env por entorno; política de reinicio automático.                           |
| **Alternativas evaluadas** | Instalar todo directamente en el servidor: configuración manual difícil de repetir. Plataforma como servicio (PaaS): planes gratuitos con suspensión o de mayor costo. |
| **Consecuencias**          | Despliegue repetible; requiere conocer Docker y reservar memoria para los contenedores.                                                                                |
| **Requerimientos**         | RNF16, RNF08                                                                                                                                                           |
| **Historias**              | HT01, HT03                                                                                                                                                             |
