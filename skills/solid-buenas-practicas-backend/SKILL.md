---
name: solid-buenas-practicas-backend
description: Aplica y verifica en el backend Python/Django las buenas prácticas del proyecto: nombres (snake_case, PascalCase, UPPER_SNAKE_CASE, español para el dominio e inglés para el framework), tipado, clases abstractas y protocolos, los cinco principios SOLID con ejemplos reales del sistema, los patrones del D08 (Strategy, State, Observer, Factory, Repository, Service Layer), inyección de dependencias, reglas de Django (transacciones, ORM sin N+1, Decimal, zona horaria, sin borrado físico) y estilo con ruff. Úsala al escribir o revisar cualquier archivo de backend/, cuando el usuario diga «SOLID», «buenas prácticas», «patrón de diseño», «Strategy», «clase abstracta», «refactoriza», «código limpio», «nombres», «PEP 8», o antes de cerrar un caso de uso.
---

# SOLID y buenas prácticas del backend

| Fase | Entradas | Salida |
|---|---|---|
| Mientras se programa y al revisar | Código de `backend/` | Código que cumple SOLID, los patrones y las convenciones |

## Meta

Que el backend se lea igual en cualquier app, que cada clase tenga un solo motivo para cambiar y que agregar una regla, una decisión o un canal nuevo no obligue a tocar lo que ya funciona. SOLID aquí no es estilo: es lo que permite probar cada regla sin HTTP y defender por qué el código está organizado así.

## Cuándo usarla

- Al escribir cualquier clase o función del backend.
- Al revisar un PR o al ejecutar `validar-contra-docs`.

## Fuentes de verdad

| Qué | Dónde |
|---|---|
| Capas y patrones aplicados | `docs/arquitectura/diseno/diseno-detallado.md` (D08 §3.1, §3.2) |
| Estrategias de decisión | `docs/arquitectura/diseno/diseno-detallado.md` §5.2 |
| Dependencias entre apps | `docs/arquitectura/estructura/estructura-monorepo.md` |
| Convenciones de nombres y API | `docs/arquitectura/estructura/convenciones.md` |
| Decisión de capas y patrones | ADR-02 en `docs/arquitectura/adr/` |

## 1. Nombres

| Elemento | Convención | Ejemplo |
|---|---|---|
| Paquetes, módulos, archivos | `snake_case` | `decidir_atencion_item.py` |
| Funciones, métodos, variables | `snake_case` | `calcular_estado()`, `fecha_prevista` |
| Clases y excepciones | `PascalCase` | `DecidirAtencionItem`, `ConflictoVersion` |
| Constantes y estados | `UPPER_SNAKE_CASE` | `PAGINACION = 20`, `"POR_COMPRAR"` |
| Privados | prefijo `_` | `_validar_cantidades()` |
| Booleanos | `es_`, `tiene_`, `puede_` | `tiene_recepciones()` |
| Pruebas | `test_huNN_caN_N_descripcion` | `test_hu04_ca6_2_rechaza_fecha_pasada` |

- **Español para el dominio, inglés para el framework:** `Pedido`, `PedidoViewSet`, `PedidoSerializer`, `PedidoRepositorio`, `models/`, `views/`.
- Los nombres del D08 no se traducen ni se cambian (`MaquinaEstados`, `GeneradorCodigo`), porque la trazabilidad depende de ellos.
- Un nombre dice qué hace, sin abreviaturas: `cantidad_enviada`, no `cant_env`.

## 2. Estilo y tipado

- PEP 8 aplicado con **ruff** (formato y lint) en el CI. Longitud de línea: la que fije la configuración de ruff (propuesta: 100).
- Anotaciones de tipo en toda función pública. `from __future__ import annotations` si hace falta.
- Docstring en cada caso de uso y regla con su trazabilidad (`HU04 · CU-04.1 · RF16 · RN06`).
- Funciones cortas: si necesita un comentario para separar partes, son dos funciones.
- Sin números ni textos mágicos: constantes con nombre o `TextChoices` para estados.
- Imports ordenados: biblioteca estándar, terceros, proyecto (ruff los ordena).

## 3. Abstracciones: clases abstractas y protocolos

| Usa | Cuándo | Ejemplo del proyecto |
|---|---|---|
| `abc.ABC` + `@abstractmethod` | Hay una plantilla con pasos fijos y código común | `MaquinaEstados` |
| `typing.Protocol` | Solo importa el contrato, no la herencia | `EstrategiaDecision`, `CanalNotificacion`, `Reloj` |
| `@dataclass(frozen=True)` | Un dato con significado propio y sin comportamiento | `EventoDominio` |

**Regla de oro de la abstracción:** se crea cuando hay **una segunda implementación real o una prueba que la necesita**. Una interfaz con una sola implementación y ninguna prueba que la sustituya es ceremonia.

## 4. SOLID con casos del sistema

### S · Responsabilidad única

| Capa | Su única responsabilidad | No hace |
|---|---|---|
| `models/` | Mapear la tabla del D07 y sus restricciones | Orquestar, saber de HTTP |
| `repositories/` | Consultar (solo lectura: `vigentes()`, `todos()`, `existe_…()`, ADR-20) | Guardar, reglas de negocio |
| `services/validadores.py` | Formatos y reglas sin estado guardado (placa, DNI, valores) | Guardar |
| `services/` | Funciones por tema; cada una orquesta un caso de uso en una transacción | Armar querysets, traducir JSON |
| `serializers/` | Traducir JSON ↔ datos, validar formato | Reglas de negocio |
| `views/` | Entrada y salida HTTP, permiso | Todo lo demás |

**Prueba para ubicar una regla:** si se puede enunciar sin mencionar HTTP, no va en `views/` ni en `serializers/`. «La fecha prevista debe ser posterior a hoy» (CU-04.6 CA6.2) va en `DecisionPostergar`.

### O · Abierto/cerrado

Extender sin modificar. El caso central es **Strategy** en la decisión de atención (D08 §5.2):

```python
class EstrategiaDecision(Protocol):
    opcion: str
    def validar(self, item: PedidoItem, datos: DatosDecision) -> None: ...
    def aplicar(self, item: PedidoItem, datos: DatosDecision) -> str: ...   # devuelve el estado destino


class DecisionPostergar:
    """RF21 · RN10 · HU04 CA6.1, CA6.2"""
    opcion = "POSTERGAR"

    def __init__(self, reloj: Reloj) -> None:
        self._reloj = reloj

    def validar(self, item, datos):
        if not datos.motivo:
            raise ValidacionNegocio("Indique el motivo de la postergación.")
        if datos.fecha_prevista <= self._reloj.hoy():
            raise ValidacionNegocio("La fecha prevista debe ser posterior a hoy.")

    def aplicar(self, item, datos):
        item.motivo_postergacion = datos.motivo
        item.fecha_prevista = datos.fecha_prevista
        return "POSTERGADO"


ESTRATEGIAS: dict[str, type[EstrategiaDecision]] = {
    e.opcion: e for e in (DecisionComprar, DecisionStock, DecisionParcial, DecisionReemplazo,
                          DecisionPostergar, DecisionConsultar, DecisionNoEnviar)
}
```

`DecidirAtencionItem` elige la estrategia por la opción y no tiene un solo `if opcion == …`. Una decisión nueva es **una clase nueva registrada**, no un `elif`. El mismo criterio vale para los canales de notificación (`CanalBandeja`, `CanalWebPush`) y los exportadores de reportes.

### L · Sustitución de Liskov

Toda estrategia, canal o repositorio cumple el contrato completo: mismas excepciones (`ValidacionNegocio`, `TransicionNoPermitida`), mismos tipos de retorno. Si una implementación necesita un `try/except` especial en quien la llama, el contrato está mal definido: se corrige el contrato.

### I · Segregación de interfaces

- Permisos por acción y por objeto, no un permiso gigante: una clase por operación en `common/permisos.py` (`PuedeGestionarCatalogos`, `PuedeRegistrarVehiculos`…, ADR-20), más clases como `EsSolicitanteOQuienRegistro` (CU-02.6 CA6.5).
- Repositorios con los métodos que su app usa, no un repositorio genérico con cincuenta consultas.
- Serializers distintos para lectura y escritura cuando exponen campos distintos (por ejemplo, el del conductor sin DNI para la mina, RNF13).

### D · Inversión de dependencias

Las funciones de servicio reciben como parámetros, con valor por defecto, lo que las pruebas necesitan sustituir:

```python
def registrar_pedido(
    pedido_nuevo: dict,
    autor: Usuario,
    *,
    publicador: PublicadorEventos = publicador_global,
    reloj: Reloj = reloj_del_sistema,
) -> Pedido:
    ...
```

- `Reloj` (implementación real `RelojDelSistema`, con la hora de Lima): nadie llama a `timezone.now()` dentro de una regla, porque así no se puede probar un plazo o un cambio de año (RN18).
- `GeneradorCodigo`: la prueba de concurrencia lo necesita (HT02 CA2).
- `PublicadorEventos`: los casos de uso no conocen a `auditoria` ni a `notificaciones` (D08 §4.1).
- La vista llama a la función sin pasar esas dependencias: el valor por defecto es la real.

## 5. Patrones del proyecto (D08 §3.2)

| Patrón | Dónde | Para qué |
|---|---|---|
| Función por caso de uso | `services/<tema>.py` (ADR-19) | Transacción, evento y push en el mismo orden, escritos a la vista en cada función |
| Strategy | 7 decisiones de atención, canales, exportadores | Agregar variantes sin tocar las existentes |
| State | `MaquinaEstadoItem`, `MaquinaEstadoDespacho`, `MaquinaEstadoOrden` | Transiciones exactas del D03 §8 |
| Observer | `PublicadorEventos` → auditoría y notificaciones | Desacoplar apps |
| Factory | `GeneradorCodigo`, `FabricaMensajes` | Crear códigos y mensajes con sus reglas |
| Repository | `repositories/` | Aislar el ORM y el bloqueo |
| Service Layer | `services/` | Un punto de entrada por caso de uso |

No se agrega otro patrón sin una razón documentada en el diseño o en un ADR.

## 6. Reglas de Django

1. **Transacción por caso de uso:** `transaction.atomic()` en cada función de servicio; push con `transaction.on_commit()`.
2. **Concurrencia:** la comparación de `version` va en el servicio, dentro de la transacción (RN22); `select_for_update()` en una consulta del repositorio, solo cuando la operación lo necesita (ADR-20).
3. **ORM sin N+1:** `select_related` y `prefetch_related` en los repositorios de listados; paginación de 20.
4. **Dinero y cantidades en `DecimalField`**, nunca `FloatField`.
5. **Fechas:** `USE_TZ = True`, guardar `timestamptz`, mostrar en America/Lima (CG7).
6. **Sin borrado físico:** `on_delete=PROTECT`, sin `destroy` en ViewSets, sin `delete()` en servicios (RN19).
7. **Sin lógica en señales de Django** (`post_save`): los efectos laterales van por eventos de dominio publicados por el servicio.
8. **Configuración por entorno:** `config/settings/` partido por entorno y variables de entorno; nunca un secreto en el código (HT01 CA3).
9. **Consultas crudas solo** para las funciones del D07 (`siguiente_correlativo`, `calcular_estado_pedido`), siempre parametrizadas.
10. **Mensajes al usuario en español** y en el error de negocio, no en la vista (CG2).

## Reglas

- SOLID se aplica para poder probar y extender, no por ceremonia: ninguna abstracción sin una segunda implementación o una prueba que la exija.
- Variantes de comportamiento con Strategy; estados con State; la orquestación, en funciones de servicio escritas de corrido.
- Ninguna regla de negocio fuera de `services/` (ADR-20: el backend no tiene carpeta `reglas/`).
- Las convenciones de nombres de este archivo son obligatorias; los nombres del D08 no se cambian.

## Errores frecuentes

| Olor | Corrección |
|---|---|
| `if opcion == "COMPRAR": … elif …` en un servicio | Una estrategia por opción |
| `timezone.now()` dentro de una regla | `Reloj` inyectado |
| Vista con más de cinco líneas de lógica | Mover al caso de uso |
| `serializer.validate_x` con una regla de negocio | Mover al dominio |
| Importar `apps.notificaciones` desde otra app | Publicar un evento |
| `Pedido.objects.filter(...)` en un servicio | Método del repositorio |
| Interfaz con una sola implementación y sin prueba | Quitarla |

## Lista de verificación

- [ ] Nombres según la tabla; dominio en español, framework en inglés.
- [ ] ruff sin errores; tipos en funciones públicas.
- [ ] Ninguna regla de negocio en vistas ni serializers.
- [ ] Variantes resueltas con Strategy, no con `if/elif`.
- [ ] Reloj, generador, repositorios y publicador inyectados.
- [ ] Transacción, `version`, `on_commit`, sin borrado físico.
- [ ] Ninguna importación entre apps fuera de la tabla del D08 §4.1.

## Skills relacionadas

- `caso-de-uso-backend`, `maquina-estados`, `eventos-auditoria-notificaciones`, `endpoint-api`, `validar-contra-docs`.
- Para el frontend: `solid-buenas-practicas-frontend`.
