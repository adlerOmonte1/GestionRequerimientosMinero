# M01 · Requerimientos no funcionales que citan sus criterios

Los RNF son de todo el sistema (lista completa en [docs/arquitectura/calidad/requerimientos-no-funcionales.md](../../../arquitectura/calidad/requerimientos-no-funcionales.md)). Aquí están los que los criterios o los RF de este módulo citan por su código.

| RNF | Categoría | Texto (D03) | Verificación |
|---|---|---|---|
| RNF11 | Seguridad | El acceso a cada función deberá controlarse por perfil en el servidor, no solo en la interfaz. | Control de acceso. |
| RNF22 | Seguridad | La sesión deberá vencer tras un periodo de inactividad configurable, y la cuenta deberá bloquearse temporalmente tras cinco intentos fallidos consecutivos de inicio de sesión. | Buenas prácticas (OWASP). |
