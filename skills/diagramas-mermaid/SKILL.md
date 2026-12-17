---
name: diagramas-mermaid
description: Escribe, corrige y verifica los diagramas del proyecto en Mermaid dentro de Markdown (casos de uso, entidad-relación, estados, actividad por módulo y secuencia por caso de uso), con las convenciones de participantes, criterios citados (CAx.y), los generadores automáticos y el renderizado con mermaid-cli para comprobar la sintaxis. Úsala cuando el usuario diga «diagrama», «secuencia», «actividad», «caso de uso», «entidad-relación», «estados», «Mermaid», «no se ve el diagrama en GitHub», o cuando un cambio de documentación afecte a un diagrama.
---

# Diagramas en Mermaid

| Fase | Entradas | Salida |
|---|---|---|
| Documentación | Caso de uso, SQL o estados | Diagrama correcto que renderiza |

## Meta

Que todos los diagramas sean texto que GitHub dibuja y cualquier IA lee, de modo que el código se pueda validar contra ellos sin imágenes.

## Cuándo usarla

- Al crear o cambiar un caso de uso, un estado, una tabla o el flujo de un módulo.
- Cuando un diagrama no renderiza.

## Fuentes de verdad

| Diagrama | Archivo | Cómo se mantiene |
|---|---|---|
| Casos de uso del sistema | `docs/diagramas/casos-de-uso.md` | `python3 scripts/docs/generar_casos_de_uso.py` |
| Entidad-relación | `docs/diagramas/entidad-relacion.md` | `python3 scripts/docs/generar_er.py` |
| Estados | `docs/diagramas/estados.md` | A mano, igual al D03 §8 |
| Actividad del módulo | `docs/modulos/Mxx-*/diagramas/actividad.md` | A mano |
| Secuencia por caso de uso | `docs/modulos/Mxx-*/diagramas/secuencia/CU-xx.y-*.md` | A mano |
| Índice | `docs/diagramas/README.md` | A mano |

**Los generados no se editan a mano:** se cambia su origen y se regeneran.

## Convenciones de los diagramas de secuencia

1. **Un archivo por caso de uso**, con el mismo nombre que el archivo del caso de uso.
2. **Cabecera:** tabla con caso de uso (enlace), actor, RF y endpoints.
3. **Participantes**, en este orden y con estos alias (solo los que se usan):

   | Alias | Nombre |
   |---|---|
   | `U` | El actor del caso de uso |
   | `FE` | Frontend Angular |
   | `SW` | Service Worker e IndexedDB |
   | `API` | API REST (ViewSet) |
   | `CU` | Caso de uso (services) |
   | `DOM` | Dominio (reglas y estados) |
   | `REP` | Repositorio |
   | `DB` | PostgreSQL |
   | `EV` | Eventos: auditoría y notificaciones |
   | `MAIL`, `PUSH`, `CRON` | Servicios externos y cron |
   | `O` | Otros usuarios implicados |

4. `autonumber` siempre.
5. **Cada `alt`, `opt` o `Note` que representa un criterio lo cita:** `alt ítem DESPACHADO (CA6.2)`. Todo CA del caso de uso aparece al menos una vez.
6. Al final, la tabla «Criterios de aceptación en el diagrama» con Sí o No por CA.
7. Patrones fijos: permiso (403) al entrar a la API; `version` con `SELECT … FOR UPDATE` (409); `COMMIT` y luego push con `-)` asíncrono.

## Convenciones de los de actividad

- `flowchart TD` con un `subgraph` por carril (Mina, Oficina, Administrador, Sistema, cron).
- Inicio y fin con `(["…"])`, decisiones con `{"…"}`.
- Todas las etiquetas entre comillas.

## Reglas de sintaxis

- En `sequenceDiagram` no uses `;` ni `#` en los textos: cortan la línea.
- Etiquetas de `flowchart` siempre entre comillas si tienen paréntesis, comas o tildes.
- Identificadores sin tildes ni espacios (`CU02_1`, `M03`).
- Un enlace desde fuera de un `subgraph` anula su `direction`: para ordenar, usa enlaces invisibles `~~~`.

## Procedimiento

1. Decide qué diagrama cambia (tabla de arriba). Si es generado, cambia su origen y regenera.
2. Edita siguiendo las convenciones.
3. **Valida el texto:**

   ```bash
   python3 scripts/docs/validar_docs.py
   ```

   Revisa enlaces, tipos de bloque, que cada CU tenga su secuencia y que cada secuencia cubra todos sus CA.
4. **Valida el dibujo** con mermaid-cli (con `npx`, previa confirmación del usuario si no está instalado):

   ```bash
   npx -p @mermaid-js/mermaid-cli mmdc -i docs/modulos/M02-registro-pedidos/diagramas/secuencia/CU-02.1-registrar-un-pedido-con-sus-items.md -o /tmp/salida.md
   ```

   Un error de sintaxis hace fallar el comando. No dejes los archivos generados en el repositorio.
5. Mira el resultado: si un diagrama sale ilegible (demasiado ancho), cambia la dirección o agrupa.

## Reglas

- El diagrama refleja la documentación; no agrega pasos que el caso de uso no respalde.
- Si el diagrama contradice al caso de uso, manda el caso de uso.
- Las imágenes del D08 quedan como referencia histórica en `docs/expediente/img/D08/`; no se actualizan.

## Lista de verificación

- [ ] Generados regenerados, no editados.
- [ ] Todos los CA citados en su secuencia.
- [ ] `validar_docs.py` en 0.
- [ ] Renderiza con mermaid-cli.

## Skills relacionadas

- `actualizar-docs`, `revisar-trazabilidad`, `leer-contexto-modulo`.
