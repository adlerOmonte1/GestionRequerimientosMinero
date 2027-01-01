# Estado del proyecto al 30/12/2026

Resumen para continuar la documentación en Google Drive. Sistema web de pedidos y despachos entre la unidad minera y la oficina de CONSMIN. Repositorio: <https://github.com/adlerOmonte1/GestionRequerimientosMinero>, rama `main`, commit `414d470`.

## 1. En una línea

Los nueve módulos (backend y frontend) están integrados en `main`. Falta el despliegue (HT03), la prueba con los usuarios y poner al día el expediente.

## 2. Código

| N.º | Módulo | Historias principales | PR backend · frontend |
|---|---|---|---|
| 1 | `cuentas` | HU01 | En `main` |
| 2 | `catalogos` | HU01 y parte de HU05 y HU07 | #36 · #34 |
| 3 | `auditoria` | HU09 | #37 · #38 |
| 4 | `pedidos` | HU02, HU03 | #39 · #40 |
| 5 | `atencion` | HU03, HU04 | #41 · #42 |
| 6 | `notificaciones` | HU08 | llegó con #43 · #46 |
| 7 | `mantenimiento` | HU07 | #43 · #47 |
| 8 | `despachos` | HU05, HU06 | #44 · #48 |
| 9 | `reportes` | HU10 | #45 · #49 |

- No hay PR abiertos. El último se fusionó el 29/12/2026.
- En GitHub, los issues #3 a #31 están cerrados. Queda abierto el #32: «HT03 · Desplegar en la nube y configurar respaldos».

### Pruebas

Última ejecución completa el 22/12/2026, sobre los mismos archivos que hoy tiene `main` (no se volvieron a correr el 30/12):

| Qué | Resultado |
|---|---|
| Backend (pytest) | 682 pruebas en verde |
| Frontend (Karma) | 356 pruebas en verde |
| API (Postman con Newman) | 339 peticiones, 481 comprobaciones, 0 fallos |

### Calendario

El D04 sitúa el 30/12 como último día del Sprint 2. El código ya cubre las historias de los sprints 1 a 5, salvo HT03. En el repositorio no constan revisiones de sprint con los usuarios ni las etiquetas de versión `v0.1.0` a `v1.0.0`.

## 3. Lo que falta

**Despliegue y operación**

- HT03: servidor, dominio y copia externa de los respaldos (por decidir).
- Integración continua: el D06 acepta GitHub Actions, pero `.github/workflows` solo tiene un `README.md`.
- P-02: detrás del servidor, la auditoría debe tomar la IP real de `X-Forwarded-For`.

**Sin comprobar en condiciones reales**

- La notificación push en un teléfono (necesita HTTPS y claves VAPID).
- La guía de despacho impresa en papel.
- El Excel exportado, abierto en Excel.

**Pruebas**

- En el módulo 6, en el frontend de los módulos 7, 8 y 9 y en las pruebas de API del 8, las pruebas se escribieron después del código.
- 16 de los 202 criterios vigentes no tienen ninguna prueba que los cite. Algunos pueden estar probados sin la cita (CA8.3 de HU04 lo está):
  HU02 CA1.6 y CA4.3 · HU03 CA2.3 · HU04 CA1.6, CA4.2, CA4.4, CA8.1, CA8.3 y CA8.4 · HU05 CA3.2 y CA4.3 · HU06 CA2.2 y CA2.3 · HU07 CA4.6 · HU09 CA2.2 y CA2.3.
  HU02 CA1.6 (registrar en menos de tres minutos) se mide con usuarios.
- **Actualización del 30/12:** 15 de esos 16 quedaron comprobados (14 con pruebas complementarias y HU04 CA8.3 por una prueba de HU02); solo falta HU02 CA1.6. Los resultados, los 27 incidentes y los borradores de los manuales están en [los anexos](../../anexos/README.md).

**Decisiones del autor** (detalle en [pendientes](../../pendientes.md))

- Por confirmar: P-15, P-16, P-17 (mantenimiento), P-18 (despachos) y P-19 (reportes).
- Abiertas: P-01 (parámetros de sesión y bloqueo fijos en la configuración), P-04 (interfaces del frontend escritas a mano), P-05, P-07 y P-20 (contradicción entre criterios de HU02).

## 4. Documentación: qué tiene Drive y qué le falta

En Drive está el expediente (D01 a D08; el D05 como mockups en PNG y Markdown), con fecha del 16 y 17/12/2026. Las copias en Markdown de D03, D04, D06, D07 y D08 tienen el mismo tamaño que las de `docs/expediente/`. Lo decidido después está solo en el repositorio.

| Documento | Cambios ya registrados hasta el 17/12 | Cambios posteriores (19 al 22/12) |
|---|---|---|
| D03 Requerimientos | RF04 sin recuperación por correo; RF22 retirado; §13 cerrado salvo el punto 5 | — |
| D04 Backlog e historias | HU01: CA2.1, CA2.2 y CA3.4 ajustados, CA3.1 a CA3.3 retirados; HU04: CU-04.7 retirado. Totales: 49 funcionalidades, 202 criterios y 186 puntos | — |
| D05 Mockups | — | Algunas pantallas construidas se apartan del mockup (W23 y W24 en P-17; W04 y W27 en P-19), por confirmar |
| D06 Arquitectura | ADR-04, 09, 11 a 14 y 17 aceptadas, ADR-15 rechazada, ADR-18 nueva; §9, §13 y §17 | ADR-19 (servicios por tema), ADR-20 (backend al estilo de la tesis), ADR-21 (frontend al estilo de la tesis, §8.1), ADR-22 (listas guardadas sin conexión, excepción al §8.4) |
| D07 Base de datos | `usuario` y `rol` propios; sin `usuario_perfil`, sin script 01 y sin `monto_compra`; §15 cerrado | Diferencias sin efecto en el comportamiento (ADR-20): sin comentarios en tablas y columnas, `fecha_creacion` con `statement_timestamp()`, `chofer.dni` como `varchar(8)`. La vista `v_pedido_resumen` no se crea (P-19, por confirmar) |
| D08 Diseño detallado | §4.1 `despachos` usa `catalogos`; §6 rutas; §10 `Usuario` y `Rol`; §11 cerrado | Rutas nuevas: `items/{id}/foto/`, `items/proveedores/`, `usuarios/opciones/`, `suscripciones-push/clave-publica/`, `ordenes/{codigo}/foto/` (P-17, por confirmar) y el filtro `mis_encargos`; cuerpos de las peticiones; las clases del §3.2 quedan como referencia |

Precisiones posteriores que están solo en los casos de uso de `docs/modulos/`: quién recibe cada aviso (CU-08.1), cómo se evalúan las alertas (CU-08.3), qué borradores se envían solos (CU-02.3) y quién puede ser solicitante (CU-02.4).

## 5. Reglas para quien actualice los documentos

1. Manda `docs/` del repositorio, fuera de `docs/expediente/`. El expediente es la copia de lo firmado.
2. No sobrescribir los documentos firmados: se crea una versión nueva.
3. No incorporar como decidido nada marcado «por confirmar» (P-15 a P-20).
4. No afirmar que el sistema está desplegado o aceptado por los usuarios: todavía no lo está.
5. Si algo falta o se contradice, preguntar al autor.

## 6. Dónde leer más

| Tema | Enlace |
|---|---|
| Avance por módulo | <https://github.com/adlerOmonte1/GestionRequerimientosMinero/tree/main/docs/plan-de-trabajo/avance> |
| Pendientes y decisiones | <https://github.com/adlerOmonte1/GestionRequerimientosMinero/blob/main/docs/pendientes.md> |
| Decisiones de arquitectura (ADR) | <https://github.com/adlerOmonte1/GestionRequerimientosMinero/tree/main/docs/arquitectura/adr> |
| Rutas de la API | <https://github.com/adlerOmonte1/GestionRequerimientosMinero/blob/main/docs/arquitectura/api/README.md> |
| Casos de uso | <https://github.com/adlerOmonte1/GestionRequerimientosMinero/tree/main/docs/modulos> |
