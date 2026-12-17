---
name: revisar-trazabilidad
description: Revisa la coherencia y la trazabilidad de toda la documentación del proyecto (HU → caso de uso → RF → criterios → diagrama de secuencia → sprint → módulo, más estados, entidad-relación, pantallas, skills y cifras de control), primero con el validador automático y luego con las revisiones manuales que el script no cubre, y entrega un informe por severidad. Úsala cuando el usuario diga «revisa la trazabilidad», «revisa la coherencia», «¿está todo completo?», «audita la documentación», al cerrar un sprint, antes de entregar un documento o después de un cambio grande en docs/.
---

# Revisar la trazabilidad

| Fase | Entradas | Salida |
|---|---|---|
| Cierre de sprint o después de cambios en `docs/` | El repositorio | Informe de coherencia por severidad |

## Meta

Que cada requerimiento se pueda seguir de punta a punta y que ningún documento contradiga a otro.

## Cuándo usarla

- Al cerrar cada sprint.
- Después de `actualizar-docs` en cambios que tocan varios módulos.
- Antes de presentar la documentación.

## Fuentes de verdad

| Qué | Dónde |
|---|---|
| Matrices de trazabilidad | `docs/trazabilidad/README.md` |
| Cifras de control | `docs/README.md` |
| Módulos | `docs/modulos/README.md` |
| Validador | `scripts/docs/validar_docs.py` |

## Procedimiento

### 1. Revisión automática

```bash
python3 scripts/docs/validar_docs.py
```

El script comprueba:

| Grupo | Comprobación |
|---|---|
| Enlaces | Ningún enlace relativo roto en los `.md` |
| Mermaid | Cada bloque tiene un tipo de diagrama válido |
| Casos de uso | Cada CU está en la matriz `matriz-hu-cu-rf.md` y en el README de su módulo, con el mismo número de CA |
| Criterios | El total de CA coincide con las cifras de control |
| Secuencias | Cada CU tiene su diagrama y este cita todos sus CA |
| Actividad | Cada módulo tiene `diagramas/actividad.md` |
| RF | Los RF existen una sola vez (los retirados se marcan con `| Estado | Retirado |`), están en `requerimientos-funcionales.md` y los cita al menos un caso de uso |
| Generados | `casos-de-uso.md` y `entidad-relacion.md` están al día con su origen |
| Skills | Cabecera, secciones obligatorias y rutas citadas existentes |
| AGENTS.md | Las rutas que cita existen |

Si el script da errores, se corrigen antes de seguir.

### 2. Revisión manual

Lo que el script no puede juzgar:

1. **Contradicciones de contenido:** un mismo dato con valores distintos en dos documentos (plazos, perfiles, nombres de comandos, rutas).
2. **Secuencia contra criterio:** el diagrama representa lo que dice el CA, no solo lo cita.
3. **Estados:** `docs/diagramas/estados.md` igual al D03 §8.
4. **API:** cada ruta usada en una secuencia está en `docs/arquitectura/api/README.md` o en `docs/pendientes.md`.
5. **Pendientes:** cada punto abierto sigue abierto; los resueltos tienen fecha y decisión.
6. **Expediente:** ninguna copia fiel difiere de `docs/expediente/`.
7. **Skills:** lo que afirman coincide con `docs/`.

## Formato del informe

```markdown
## Revisión de trazabilidad · <alcance> · <fecha>

**Validador:** 0 problemas / n problemas

### Bloqueantes
Impiden programar o hacen falso un documento (enlace roto a un CU, CA sin secuencia, contradicción de regla).

### Inconsistencias
Datos que no coinciden entre documentos.

### Pendientes
Rutas o decisiones usadas que siguen sin confirmar.

### Menores
Redacción, formato.

| # | Severidad | Archivo | Hallazgo | Corrección propuesta |
|---|---|---|---|---|
```

## Reglas

- Informa y propone; corrige solo lo que el usuario apruebe (`actualizar-docs`).
- Un hallazgo sin archivo y referencia no es un hallazgo.

## Lista de verificación

- [ ] Validador en 0.
- [ ] Las 7 revisiones manuales hechas.
- [ ] Informe con severidades entregado.

## Skills relacionadas

- `actualizar-docs`, `diagramas-mermaid`, `flujo-git-y-sprints` (cierre de sprint).
