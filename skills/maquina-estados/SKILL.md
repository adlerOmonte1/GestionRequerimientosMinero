---
name: maquina-estados
description: Implementa las máquinas de estado del ítem, del despacho y de la orden de mantenimiento, y la calculadora del estado del pedido, copiando exactamente las transiciones del D03 §8 (transcritas en docs/diagramas/estados.md), con TransicionNoPermitida (409) para todo lo demás y una prueba por transición. Úsala cuando el usuario diga «máquina de estados», «transición», «cambia el estado de…», «estado calculado del pedido», «409 TransicionNoPermitida», o cuando un caso de uso cambie el campo `estado` de un ítem, despacho u orden.
---

# Máquina de estados

| Fase | Entradas | Salida |
|---|---|---|
| Antes del primer caso de uso que cambia un estado | Entidad (ítem, despacho, orden, pedido) | Clase de dominio y pruebas de cada transición |

## Meta

Que el sistema permita **exactamente** las transiciones del D03 §8, ni una más ni una menos, y que cualquier otra se rechace igual en todo el sistema.

## Cuándo usarla

- Al crear la máquina de una entidad.
- Cuando un caso de uso necesita un evento que la máquina no tiene (primero se revisa el D03).

## Fuentes de verdad

| Qué | Dónde |
|---|---|
| Estados y transiciones en Mermaid | `docs/diagramas/estados.md` |
| Texto original (manda si difiere) | `docs/expediente/D03-especificacion-requerimientos.md` §8 |
| Diagramas originales | D08 §8, figuras 14 a 17 en `docs/expediente/img/D08/` |
| Patrón State y errores | `docs/arquitectura/diseno/diseno-detallado.md` (D08 §3.2, §3.3) |
| Nombres de eventos (aceptados el 17/12/2026) | `docs/expediente/D08-diseno-detallado-uml.md` §11 punto 4 |
| Función del estado del pedido en la base | `calcular_estado_pedido` en `docs/arquitectura/base-de-datos/scripts-sql/03_funciones_y_disparadores.sql` |

## Las cuatro piezas

| Pieza | Tipo | App · capa | Fuente |
|---|---|---|---|
| `MaquinaEstadoItem` | Máquina | `atencion/services/estados.py` | D03 §8.1, figura 14 |
| Estado del pedido | **Calculado**, no máquina: `CalculadoraEstadoPedido` | `atencion/services/estados.py` | D03 §8.3, figura 15, RN02 |
| `MaquinaEstadoOrden` | Máquina | `mantenimiento/services/estados.py` | D03 §8.2, figura 16 |
| `MaquinaEstadoDespacho` | Máquina | `despachos/services/estados.py` | D03 §8.4, figura 17 |

## Procedimiento

1. Abre la sección de la entidad en `docs/diagramas/estados.md` y su tabla en el D03 §8.
2. Crea la subclase de `common.estados.MaquinaEstados` (se crea con el primer módulo que la necesite) y escribe **una fila por transición**: estado origen, evento, estado destino y perfil que la realiza.

   ```python
   class MaquinaEstadoDespacho(MaquinaEstados):
       """D03 §8.4 · D08 figura 17. No agregar transiciones sin cambiar antes el D03."""
       TRANSICIONES = {
           # (origen, evento): destino
           ("EN_TRANSITO", "recibir"): "RECIBIDO",
           ("EN_TRANSITO", "anular"): "ANULADO",
           # … una línea por cada transición de docs/diagramas/estados.md
       }
   ```

   El ejemplo muestra la forma; las filas reales se copian del documento, completas.
3. `siguiente(estado, evento)` devuelve el destino o lanza `TransicionNoPermitida` (409).
4. Los **datos obligatorios** de cada transición (motivo, responsable, taller, fecha) no van en la máquina: los valida el caso de uso o la estrategia, con `ValidacionNegocio` (400).
5. **Estado del pedido:** `CalculadoraEstadoPedido` evalúa las 8 condiciones en el orden del D03 §8.3 (ANULADO, CERRADO, RECIBIDO_CON_PENDIENTES, DESPACHADO, DESPACHO_PARCIAL, EN_ATENCION, LEIDO, ENVIADO) y toma la primera que se cumple. Se recalcula en la misma transacción de cada cambio de ítem o lectura (CU-04.8 CA8.2). Debe dar el mismo resultado que `calcular_estado_pedido` del D07; las pruebas P13 a P16 lo verifican.
6. **Pruebas** (skill `pruebas-desde-criterios`):
   - una por cada transición permitida;
   - por cada estado, al menos un evento no permitido que da 409;
   - para el pedido, un caso por cada una de las 8 condiciones (CU-04.8 CA8.3).

## Reglas

- La máquina no conoce HTTP, ORM ni usuarios: recibe estado y evento, devuelve estado.
- Una vista nunca cambia `estado`; un serializer nunca lo acepta como dato de entrada (CU-04.8 CA8.5).
- Los nombres de los eventos son los del D08 §11 punto 4 (comprar, stock, postergar, no_enviar, despachar, recibir, faltar…), aceptados el 17/12/2026.
- Si `estados.md` y el D03 difieren, manda el D03 y se corrige `estados.md` con `diagramas-mermaid`.

## Lista de verificación

- [ ] Todas las filas del D03 §8 de la entidad están en `TRANSICIONES`, y ninguna más.
- [ ] Cualquier otra combinación lanza `TransicionNoPermitida`.
- [ ] Pruebas de transiciones permitidas y no permitidas en verde.
- [ ] Calculadora del pedido igual a `calcular_estado_pedido` (P13–P16).

## Skills relacionadas

- Se usa desde: `caso-de-uso-backend`.
- Para corregir el diagrama: `diagramas-mermaid`.
- Siempre: `solid-buenas-practicas-backend`.
