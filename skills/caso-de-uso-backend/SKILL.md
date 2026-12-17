---
name: caso-de-uso-backend
description: Implementa un caso de uso del backend como servicio que hereda de CasoDeUso (Template Method del D08): validar, aplicar con repositorio, bloqueo y versión, máquina de estados, eventos de auditoría y bandeja en la misma transacción y Web Push con transaction.on_commit, siguiendo paso a paso su diagrama de secuencia y cubriendo cada criterio de aceptación. Úsala cuando el usuario diga «implementa el CU…», «programa el servicio de…», «la lógica de negocio de…», «RegistrarPedido», «DecidirAtencionItem» o cualquier operación que cree, modifique, cambie de estado o anule datos.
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
| Plantilla, capas, errores, transacción | `docs/arquitectura/diseno/diseno-detallado.md` (D08 §3.1 a §3.4, §5.1) |
| Estrategias de decisión (HU04) | `docs/arquitectura/diseno/diseno-detallado.md` §5.2 |
| Reglas de negocio | `docs/arquitectura/calidad/reglas-negocio.md` |
| Clases sugeridas por historia | `docs/trazabilidad/diseno-por-historia.md` |
| Códigos PED/DES/MAN | `siguiente_correlativo` (D07 §7.5, RN18) |

## La plantilla (D08 §3.2, §3.4, §5.1)

`CasoDeUso.ejecutar()` abre `transaction.atomic()` y llama, en orden:

| Método | Hace | Falla con |
|---|---|---|
| `validar()` | Datos obligatorios y reglas del D03 que no dependen del estado guardado | `ValidacionNegocio` 400, `SinPermiso` 403 |
| `aplicar()` | Obtiene la entidad con el repositorio (bloqueo + `version`), pide la transición a la máquina, guarda, recalcula el pedido si aplica | `ConflictoVersion` 409, `TransicionNoPermitida` 409 |
| `eventos()` | Devuelve los `EventoDominio`; los suscriptores escriben auditoría y bandeja **dentro** de la transacción | — |
| `despues_de_confirmar()` | Web Push con `transaction.on_commit()` | Nunca revierte la operación |

```python
class AnularDespacho(CasoDeUso):
    """HU05 · CU-05.5 · RF54 · RN19, RN22
    Secuencia: docs/modulos/M04-despacho-traslado/diagramas/secuencia/CU-05.5-anular-un-despacho.md
    """

    def validar(self):
        if not self.datos.motivo:
            raise ValidacionNegocio("Indique el motivo de la anulación.")

    def aplicar(self):
        despacho = self.repos.despachos.bloquear(self.codigo, self.datos.version)  # 409 si la versión cambió
        if despacho.tiene_recepciones():
            raise TransicionNoPermitida("El despacho ya tiene recepciones.")        # CA5.2
        despacho.estado = MaquinaEstadoDespacho().siguiente(despacho.estado, "anular")
        # … ítems a EN_ALMACEN, equipos al estado previo, recalcular pedidos (CA5.1, CA5.4)

    def eventos(self):
        return [EventoDominio("DespachoAnulado", ...)]
```

El ejemplo muestra la forma; las firmas exactas de `core` se fijan al programarlo en la HT01 y se documentan.

## Procedimiento

1. Abre la ficha de contexto y el diagrama de secuencia. **Cada `alt` es una rama del código y cada CA citado una prueba.**
2. Confirma que las pruebas del caso de uso existen y fallan (`pruebas-desde-criterios`).
3. Crea la clase en `apps/<app>/services/` con el nombre del D08 si existe (`RegistrarPedido`, `DecidirAtencionItem`…). Si el D08 no lo nombra, usa verbo + objeto en español y anótalo en la ficha.
4. Docstring con historia, CU, RF, reglas y ruta del diagrama de secuencia.
5. Implementa `validar()`, `aplicar()`, `eventos()` y, si notifica, `despues_de_confirmar()`, en el orden de la secuencia.
6. Repositorio: las consultas viven en `repositories/`; el servicio no arma querysets.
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
- [ ] Transacción, versión, máquina de estados, eventos y push en el orden de la plantilla.
- [ ] CG1 a CG6 cumplidos.
- [ ] Docstring con la trazabilidad.

## Skills relacionadas

- Antes: `leer-contexto-modulo`, `pruebas-desde-criterios`, `maquina-estados`.
- Junto: `eventos-auditoria-notificaciones`.
- Después: `endpoint-api`, `validar-contra-docs`.
- Siempre: `solid-buenas-practicas-backend`.
