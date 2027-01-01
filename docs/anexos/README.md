# Anexos para la documentación del proyecto

Sistema de pedidos y despachos mina–oficina de CONSMIN. Preparados el **30/12/2026** sobre `main` (commit `414d470`), para redactar en Google Drive los documentos del proyecto.

## Qué anexo alimenta cada documento

| Documento a generar | Anexos |
|---|---|
| Plan de pruebas y casos de prueba (D09) | [01](01-plan-de-pruebas.md), [02](02-casos-de-prueba.md), [03](03-resultados-de-pruebas.md) |
| Registro de incidentes (D10) | [04](04-registro-de-incidentes.md) |
| Control de versiones (D11) | [05](05-control-de-versiones.md) |
| Manual técnico | [06](06-manual-tecnico.md) |
| Manual de usuario | [07](07-manual-de-usuario.md) e [imágenes](capturas/) |

Evidencias de las pruebas: carpeta [evidencias/](evidencias/).

## Instrucciones para quien redacta los documentos

1. Use solo lo que está en estos anexos y en `docs/`. No invente fechas, firmas, usuarios, resultados ni aprobaciones.
2. Conserve la diferencia entre **aprobado por prueba automática** y **aceptado por el usuario**. Ningún usuario ha probado todavía el sistema.
3. Lo marcado **(propuesta)** o **pendiente** se presenta así, no como hecho: versiones v0.1.0 a v1.0.0 (no existen etiquetas), severidad de los incidentes y criterios de entrada.
4. El sistema **no está desplegado**: no afirme respaldos, HTTPS ni disponibilidad.
5. Las decisiones P-15 a P-20 de `docs/pendientes.md` **no están confirmadas**.
6. Los nombres y datos de las imágenes son ficticios.
7. La razón social en los documentos es **CONSTRUCCION Y MINERIA E.I.R.L.TDEA** (CONSMIN E.I.R.L.TDEA).
8. El expediente D01 a D08 ya existe: estos documentos lo continúan y no lo reemplazan.

## Resumen en cifras

| Dato | Valor |
|---|---|
| Criterios de aceptación vigentes | 202: 201 con prueba aprobada, 1 sin ejecutar |
| Pruebas automáticas | 682 de backend y 356 de frontend, todas aprobadas; 12 complementarias |
| Colección de la API | 339 solicitudes, 481 comprobaciones, 0 fallos |
| Cobertura | Backend 98 % · frontend 88 % de líneas |
| Incidentes | 27: 20 cerrados, 7 abiertos (ninguno de severidad alta) |
