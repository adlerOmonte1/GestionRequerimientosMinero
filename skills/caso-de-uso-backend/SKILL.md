---
name: caso-de-uso-backend
description: Implementa un caso de uso del backend como una función de un servicio por tema (ADR-19): validar, aplicar con repositorio, bloqueo y versión, máquina de estados, eventos de auditoría y bandeja en la misma transacción y Web Push con transaction.on_commit, siguiendo paso a paso su diagrama de secuencia y cubriendo cada criterio de aceptación. Úsala cuando el usuario diga «implementa el CU…», «programa el servicio de…», «la lógica de negocio de…», «RegistrarPedido», «DecidirAtencionItem» o cualquier operación que cree, modifique, cambie de estado o anule datos.
---

# Caso de uso del backend

| Fase | Entradas | Salida |
|---|---|---|
| Implementación | Ficha de `leer-contexto-modulo` y pruebas en rojo | Servicio en `apps/<app>/services/` con sus pruebas en verde |

## Meta

Que cada operación del sistema haga lo mismo que dice su diagrama de secuencia, en una sola transacción, auditada, notificada y segura frente a cambios simultáneos.

## Cuándo usarla

- Para toda operación que escribe datos.

## Cuándo no usarla

- Consultas de solo lectura (listados, detalle, reportes): van en el repositorio y la vista (`endpoint-api`).

## Fuentes de verdad

| Qué | Dónde |
|---|---|
| Criterios | `docs/modulos/Mxx-*/casos-de-uso/CU-xx.y-*.md` |
| Pasos y ramas | `docs/modulos/Mxx-*/diagramas/secuencia/CU-xx.y-*.md` |
| Capas, errores, transacción | `docs/arquitectura/diseno/diseno-detallado.md` (D08 §3.1 a §3.4) y `docs/arquitectura/adr/ADR-19-*.md` y `ADR-20-*.md` (estilo de la tesis) |
| Estrategias de decisión (HU04) | `docs/arquitectura/diseno/diseno-detallado.md` §5.2 |
| Reglas de negocio | `docs/arquitectura/calidad/reglas-negocio.md` |
| Clases sugeridas por historia | `docs/trazabilidad/diseno-por-historia.md` |
| Códigos PED/DES/MAN | `siguiente_correlativo` (D07 §7.5, RN18) |

## La forma: la del sistema de la tesis minera (ADR-19 y ADR-20)

`apps/<app>/services/` tiene **pocos archivos, uno por tema** (cuentas: `autenticacion.py` y `usuarios.py`; catalogos: `catalogos.py`, `items.py`, `parametros.py`, `vehiculos.py`), más `validadores.py` (formatos: placa, DNI, valores) y `_eventos.py` (eventos que se repiten) cuando hacen falta. Cada caso de uso es una **función**. Sin clase base, sin dataclasses, sin carpeta `reglas/`.

**La función recibe el objeto ya resuelto por la vista** (la búsqueda por id y el 404 son de HTTP): `crear_x(datos, autor)`, `actualizar_x(obj, datos, autor)`, `desactivar_x(obj, autor)`, `activar_x(obj, autor)`. `datos` son los datos ya validados por el serializer.

| Paso | Hace | Falla con |
|---|---|---|
| 1. Validar | Formato y reglas del D03 con `validadores.py` y las consultas `existe_…` del repositorio, **antes** de abrir la transacción | `ValidacionNegocio` 400 |
| 2. `with transaction.atomic()` | Abre la transacción | — |
| 3. Aplicar y guardar | Cambia el objeto y `obj.save()` (los repositorios solo leen). Si hay `version`, se compara aquí | `ConflictoVersion` 409, `TransicionNoPermitida` 409 |
| 4. Publicar | `publicador.publicar(EventoDominio(...))` **dentro** de la transacción | — |
| 5. Push | `transaction.on_commit(...)` para el Web Push, después de confirmar | Nunca revierte |

```python
def registrar_vehiculo(datos: dict, autor, *, publicador=publicador_global) -> Vehiculo:
    """CU-05.1 CA1.1 a CA1.3. `datos["tipo_vehiculo"]` llega como instancia vigente."""
    placa = validar_placa(datos["placa"])
    if VehiculoRepositorio.existe_placa(placa):
        raise ValidacionNegocio(MENSAJE_PLACA_DUPLICADA, campo="placa")
    ...
    with transaction.atomic():
        chofer = Chofer.objects.create(**conductor)
        vehiculo = Vehiculo.objects.create(placa=placa, ..., chofer_habitual=chofer)
        publicador.publicar(EventoDominio(nombre="VehiculoRegistrado", accion=Accion.CREAR, ...))
    return vehiculo
```

Reglas de escritura:

- **Los mensajes del caso de uso son constantes al inicio del archivo**, con el texto exacto del criterio; las pruebas los comparan tal cual.
- **Las dependencias que una prueba necesita cambiar** (`publicador`, `reloj`) son parámetros con valor por defecto (`publicador_global`, `reloj_del_sistema`).
- **Un error por situación**: la excepción de `common/excepciones.py` que corresponde, nunca una de `rest_framework`.
- **Si el rechazo debe conservar lo que se escribió** (el intento fallido de ingreso, CA1.3), el error se lanza **después** del `with transaction.atomic()`.
- Solo bloquea la fila (`select_for_update`) la operación que lo necesita de verdad (el conteo de intentos de ingreso); las demás trabajan sobre el objeto que entregó la vista.
- Las funciones privadas de apoyo llevan `_` y van antes de las públicas que las usan, como en la tesis.

## Procedimiento

1. Abre la ficha de contexto y el diagrama de secuencia. **Cada `alt` es una rama del código y cada CA citado una prueba.**
2. Confirma que las pruebas del caso de uso existen y fallan (`pruebas-desde-criterios`).
3. Agrega la función al servicio de su tema en `apps/<app>/services/` (o crea el archivo del tema si es el primero). Nombre: verbo + objeto en español (`registrar_pedido`, `anular_despacho`), traducción del nombre del D08 si existe.
4. Docstring con historia, CU, RF, reglas y ruta del diagrama de secuencia.
5. Escribe los pasos de la tabla de arriba en el orden de la secuencia.
6. Repositorio: las consultas de lectura viven en `repositories/`; el servicio no arma querysets, pero guarda con `obj.save()`.
7. Si genera un código PED, DES o MAN, pídelo a `GeneradorCodigo` **dentro** de la transacción.
8. Si cambia un ítem, recalcula el pedido con `CalculadoraEstadoPedido` en la misma transacción (CU-04.8 CA8.2).
9. Corre las pruebas hasta verlas en verde; después `validar-contra-docs`.

## Reglas

- Todo en una transacción: si algo falla, nada queda a medias, ni la auditoría (CG6, CU-09.1 CA1.3).
- El push nunca va dentro de la transacción (D06 §12.1).
- La versión que envía el usuario se compara siempre en entidades con `version` (RN22, CG4).
- Ningún `delete()`: anular o desactivar (RN19, CG5).
- Mensajes de error en español, dirigidos al usuario (CG2).
- El servicio no importa nada de `views/` ni de `serializers/`.

## Lista de verificación

- [ ] Una rama por cada `alt` del diagrama de secuencia.
- [ ] Cada CA del caso de uso con su prueba en verde.
- [ ] Transacción, versión, máquina de estados, eventos y push en el orden de la tabla.
- [ ] CG1 a CG6 cumplidos.
- [ ] Docstring con la trazabilidad.

## Skills relacionadas

- Antes: `leer-contexto-modulo`, `pruebas-desde-criterios`, `maquina-estados`.
- Junto: `eventos-auditoria-notificaciones`.
- Después: `endpoint-api`, `validar-contra-docs`.
- Siempre: `solid-buenas-practicas-backend`.
