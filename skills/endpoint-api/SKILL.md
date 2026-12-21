---
name: endpoint-api
description: Expone un caso de uso o una consulta en la API REST `/api/v1/` con Django REST Framework según el D06 §7.4 y el D08 §6: ViewSet sin reglas de negocio, rutas en español y en plural, cambios de estado como acciones POST con nombre, permisos por perfil y por objeto, serializers solo de formato, paginación de 20, errores 400/401/403/404/409 en español, documentación OpenAPI con drf-spectacular y la colección de Postman. Úsala cuando el usuario diga «crea el endpoint», «la ruta de…», «la vista de…», «ViewSet», «serializer», «permiso», «OpenAPI», «Postman» o «la API devuelve…».
---

# Endpoint de la API

| Fase | Entradas | Salida |
|---|---|---|
| Implementación, después del caso de uso | Servicio en verde y su ruta en el D08 §6 | Vista, serializer, URL, permisos y OpenAPI |

## Meta

Que la API sea una capa delgada y predecible: recibe, valida formato, comprueba el perfil, llama al caso de uso y responde siempre igual.

## Cuándo usarla

- Para cada ruta de `docs/arquitectura/api/README.md` que entra en el sprint.

## Fuentes de verdad

| Qué | Dónde |
|---|---|
| Rutas, casos de uso, perfiles y módulo | `docs/arquitectura/api/README.md` (D08 §6, aceptadas el 17/12/2026) |
| Errores de negocio | `docs/arquitectura/api/README.md` §Errores (D08 §3.3) |
| Convenciones de la API | `docs/arquitectura/estructura/convenciones.md` §API |
| Respuestas esperadas de cada caso de uso | `docs/modulos/Mxx-*/diagramas/secuencia/CU-xx.y-*.md` |
| Seguridad (CSRF, sesión, perfiles) | `docs/arquitectura/seguridad/README.md` |

## Procedimiento

1. **Busca la ruta** en la tabla de la API. Si no está, no la inventes: anótala en `docs/pendientes.md` y pregunta. Todas las rutas del sistema ya están en la tabla; una ruta nueva se agrega ahí primero (skill `actualizar-docs`).
2. **Vista** en `apps/<app>/views/`, como en la tesis minera (ADR-20): vistas genéricas (`ListCreateAPIView`, `GenericAPIView`) o un `ViewSet` con mixins explícitos y sin `DestroyModelMixin`. Los catálogos heredan de `CatalogoViewSet` y solo dicen `repositorio`, `serializer_salida` y `serializer_alta`.
   - Lectura: `list` con el repositorio (`vigentes()` por defecto, `todos()` con `?incluir_inactivos=true`), `filters.py` y paginación de 20.
   - Escritura: una acción `@action(detail=True, methods=["post"], url_path="anular")` por cada cambio de estado. Nunca `PATCH` del campo `estado`, nunca `destroy`.
   - La vista: `entrada = XCreateSerializer(data=request.data)`, `entrada.is_valid(raise_exception=True)`, resuelve el objeto con `self.get_object()` y llama a la función del servicio con `entrada.validated_data`. Nada más.
3. **Identificadores:** pedidos, despachos y órdenes por `codigo`; ítems, vehículos, equipos y usuarios por `id` (D08 §6, propuesta).
4. **Serializers:** solo formato y tipos. Ocultan lo que el perfil no debe ver, por ejemplo DNI y teléfono del conductor a la unidad minera (RNF13, CU-05.1 CA1.5). Ninguno acepta `estado`.
5. **Permisos:** la clase `Puede…` de `common/permisos.py` que corresponde a la operación (una por operación; la app la elige en `permissions.py`), más permiso por objeto cuando el criterio lo exige («solicitante, quien registró o Administrador», CU-02.6 CA6.5).
6. **Errores:** los lanza el caso de uso y los traduce `ManejadorErrores`:

   | Error | HTTP | Frontend |
   |---|---|---|
   | `ValidacionNegocio` | 400 | Mensaje junto al campo |
   | sesión vencida | 401 | Inicio de sesión sin perder borradores |
   | `SinPermiso` | 403 | Aviso |
   | no existe | 404 | — |
   | `TransicionNoPermitida`, `ConflictoVersion` | 409 | Recarga y avisa |

7. **Concurrencia:** las acciones sobre entidades con `version` la reciben en el cuerpo (RN22).
8. **URL** en `apps/<app>/urls.py`, incluida bajo `/api/v1/`.
9. **OpenAPI:** `extend_schema` con descripción, perfiles y respuestas; el esquema se publica en `/api/docs/` solo para el Administrador (D06 §7.4, HT03 CA4).
10. **Postman:** regenera la colección desde el esquema cuando exista (`postman/README.md`).
11. **Pruebas de API:** por endpoint, una de éxito, una de 403 por perfil y las de 400/409 que el diagrama de secuencia muestra (CG1).

## Reglas

- Sin lógica de negocio en vistas ni serializers.
- Sin `DELETE` (RN19).
- Mensajes en español (CG2).
- CSRF en todo lo que modifica datos (D06 §13).
- Las fechas salen en ISO 8601 con zona; el frontend las muestra en hora de Lima (CG7).

## Lista de verificación

- [ ] Ruta, método y perfiles iguales a la tabla de la API.
- [ ] Vista delgada; el caso de uso hace el trabajo.
- [ ] Permisos por perfil y por objeto con prueba de 403.
- [ ] Respuestas iguales al diagrama de secuencia.
- [ ] Documentada en OpenAPI.

## Skills relacionadas

- Antes: `caso-de-uso-backend`.
- Después: `feature-angular`, `validar-contra-docs`.
- Siempre: `solid-buenas-practicas-backend`.
