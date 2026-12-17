# ADR-11 · Tareas programadas con cron y comandos de gestión de Django

> Copia fiel del D06 §14. Índice: [README.md](README.md).

| **Estado**                 | Propuesta – pendiente de confirmar por el usuario                                                                                                        |
|----------------------------|----------------------------------------------------------------------------------------------------------------------------------------------------------|
| **Contexto**               | Hay que revisar plazos cada 5 minutos (RF43), reintentar push y respaldar la base cada día.                                                              |
| **Decisión**               | Un contenedor «tareas» con cron que ejecuta comandos de Django (alertas_por_plazo, reintentar_push, respaldar_bd), registrando cada ejecución.           |
| **Alternativas evaluadas** | Celery con Redis: más contenedores y memoria para un volumen muy bajo. Tareas programadas del proveedor de nube: dependen del proveedor y suelen costar. |
| **Consecuencias**          | Simple y sin servicios extra; las tareas deben ser cortas y seguras si se ejecutan dos veces.                                                            |
| **Requerimientos**         | RNF07, RNF08                                                                                                                                             |
| **Historias**              | HU08, HT03                                                                                                                                               |
