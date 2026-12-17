# ADR-10 · Autorización por perfil verificada siempre en el servidor

> Copia fiel del D06 §14. Índice: [README.md](README.md).

| **Estado**                 | Aceptada                                                                                                        |
|----------------------------|-----------------------------------------------------------------------------------------------------------------|
| **Contexto**               | Un usuario no debe ejecutar acciones de otro perfil aunque cambie la URL o llame a la API directamente (RNF11). |
| **Decisión**               | Clases de permiso de DRF por perfil y por objeto en cada vista; los guards de Angular solo ocultan opciones.    |
| **Alternativas evaluadas** | Confiar en el menú del frontend: inseguro.                                                                      |
| **Consecuencias**          | Cada vista nueva necesita su permiso y su prueba de acceso.                                                     |
| **Requerimientos**         | RNF11                                                                                                           |
| **Historias**              | HU01–HU10                                                                                                       |
