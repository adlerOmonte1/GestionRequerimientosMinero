# Definición de listo, de terminado y criterios generales

> Copia fiel de [D04 4.5.](../expediente/D04-product-backlog-historias-usuario.md).

### 4.5. Definición de listo (DoR)

La parte de una historia que entra a un sprint debe cumplir que:

- Está redactada en el formato acordado y sus criterios de aceptación son claros.
- Está estimada y es lo bastante pequeña para completarse en el sprint.
- Sus dependencias están identificadas y resueltas o previstas en el mismo sprint.
- Cuenta con el prototipo de las pantallas involucradas, cuando corresponde.

### 4.6. Definición de terminado (DoD)

La parte de una historia correspondiente a un sprint está terminada cuando:

- Cumple todos sus criterios de aceptación, incluidos los generales del numeral 4.7, y fue demostrada en el entorno de pruebas.
- Tiene pruebas automáticas de sus reglas de negocio y estas se ejecutan con éxito.
- El código sigue las pautas de capas y principios SOLID, y fue revisado antes de integrarse a la rama principal.
- Registra la auditoría de sus operaciones y respeta el control de acceso por perfil.
- Cumple los requerimientos no funcionales aplicables (usabilidad, rendimiento y seguridad).
- Está registrada en el control de versiones con commits convencionales y no deja incidentes críticos abiertos.
- Se actualizó el registro de cambios y la documentación afectada.

### 4.7. Criterios de aceptación generales

Los siguientes criterios se aplican a todas las funcionalidades y no se repiten en cada historia. Se verifican en cada sprint como parte de la definición de terminado:

| **Código** | **Aspecto**    | **Criterio**                                                                                                                                                                                                 |
|------------|----------------|--------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| CG1        | Permisos       | **Dado** un usuario sin permiso para una operación, **cuando** la solicita desde la interfaz o directamente a la API, **entonces** el servidor la rechaza y no se modifica ningún dato (RNF11).              |
| CG2        | Validación     | **Dado** un dato obligatorio faltante o con formato inválido, **cuando** se intenta guardar, **entonces** el sistema no guarda, indica en español qué dato corregir y repite la validación en el servidor.   |
| CG3        | Auditoría      | **Dada** una operación que crea, modifica, cambia de estado o anula un registro, **cuando** se completa, **entonces** queda en la auditoría con su autor, fecha, hora y valores anterior y posterior (RF44). |
| CG4        | Concurrencia   | **Dado** un registro que otro usuario modificó después de abierto, **cuando** se intenta guardar, **entonces** el sistema rechaza el cambio y pide actualizar la información (RN22).                         |
| CG5        | Baja lógica    | **Dado** un registro anulado o desactivado, **cuando** se consulta, **entonces** permanece visible en el historial; nada se elimina físicamente (RN19).                                                      |
| CG6        | Integridad     | **Dada** una operación interrumpida por un error o por la pérdida de conexión, **cuando** falla el guardado, **entonces** el sistema lo informa y no deja datos a medias.                                    |
| CG7        | Fechas y horas | **Dada** cualquier fecha u hora registrada, **cuando** se muestra, **entonces** figura en hora de Perú, con el formato dd/mm/aaaa hh:mm.                                                                     |
| CG8        | Compatibilidad | **Dada** cualquier pantalla, **cuando** se usa en Chrome para Android, Safari para iPhone o un navegador de escritorio, **entonces** funciona y se adapta al tamaño de la pantalla (RNF14).                  |
