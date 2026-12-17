# Flujo de trabajo con IA

La regla de oro: **la documentación manda**. La IA programa a partir de lo que está en `docs/` y nada más. Si algo falta o se contradice, se detiene, lo anota en `docs/pendientes.md` y pregunta.

## Para cada módulo

Se sigue la skill `desarrollar-modulo` y el [plan por módulo](plan-de-desarrollo-por-modulo.md): un módulo (carpeta de app) a la vez, primero su backend hasta Postman (parte B, pasos B0 a B4) y luego su frontend (parte F, pasos F1 a F4), cada paso con su puerta. Dentro de cada paso, para cada funcionalidad:

## Para cada funcionalidad

1. **Elegir** el caso de uso del sprint en curso ([sprints.md](sprints.md) y [matriz](../trazabilidad/matriz-hu-cu-rf.md)).
2. **Leer el contexto** con la skill `leer-contexto-modulo`: `AGENTS.md` raíz, `AGENTS.md` del módulo, el caso de uso, sus RF, las reglas de negocio, los estados, los endpoints y las clases que nombra.
3. **Escribir las pruebas primero** con la skill `pruebas-desde-criterios`: una prueba por criterio de aceptación, con el código del criterio en el nombre.
4. **Implementar** de abajo hacia arriba (modelo → repositorio → dominio → caso de uso → serializer → vista → URL), con las skills `crear-app-django`, `caso-de-uso-backend`, `maquina-estados` y `endpoint-api`. En el frontend, `feature-angular`.
5. **Validar** con la skill `validar-contra-docs`: compara el código con el caso de uso, el D08 y el D07, y lista las diferencias.
6. **Cerrar**: commits convencionales que citan la HU y el CA, actualizar la documentación afectada (skill `actualizar-docs`) y cumplir la definición de terminado.

## Lo que la IA no hace sola

- Elegir una tecnología, biblioteca o versión que no esté en [tecnologias.md](../arquitectura/estructura/tecnologias.md).
- Agregar estados, transiciones, campos, tablas o rutas que no estén en el D03, D07 o D08.
- Resolver un punto de [pendientes.md](../pendientes.md). Usa la propuesta del documento, la marca como propuesta y avisa.
- Cambiar un criterio de aceptación para que una prueba pase.

## Cómo pedirle trabajo a la IA

> «Implementa CU-02.1 Registrar un pedido con sus ítems (HU02, M02). Lee primero el contexto del módulo. Escribe las pruebas de CA1.1 a CA1.x, después el código, y al final valida contra los docs.»
