# Anexo 03 · Informe de resultados de las pruebas

**Fecha:** 30/12/2026 · **Versión probada:** `main`, commit `414d470` · **Entorno:** instalación nueva en Docker, datos ficticios.

## 1. Instalación desde cero (RNF16)

Construcción de imágenes → base de datos → migraciones → arranque → creación del Administrador: **sin errores**. Registro: [evidencias/instalacion.log](evidencias/instalacion.log).

## 2. Pruebas automáticas

| Comprobación | Resultado | Evidencia |
|---|---|---|
| Backend (pytest) | **682 aprobadas, 0 fallidas**, 12 s; cobertura 98 % (9566 sentencias, 176 sin ejecutar) | [pytest.log](evidencias/pytest.log) |
| Frontend (Karma) | **356 aprobadas, 0 fallidas** | [karma.log](evidencias/karma.log) |
| Cobertura del frontend | Sentencias 87,9 % · ramas 72,8 % · funciones 83,9 % · líneas 87,7 % | [karma.log](evidencias/karma.log) |
| Colección de Postman (Newman, base recién creada) | **339 solicitudes, 481 comprobaciones, 0 fallos**; respuesta media 76 ms | [newman.log](evidencias/newman.log) |
| Criterios sin prueba propia (12 pruebas complementarias) | **12 aprobadas** | [log](evidencias/pruebas_complementarias.log) · [código](evidencias/pruebas_complementarias.py) |
| ruff (estilo y formato) | Sin avisos; 337 archivos con formato correcto | [analisis-estatico.log](evidencias/analisis-estatico.log) |
| ESLint y Prettier | Sin avisos | ídem |
| Legibilidad y estilos | 0 problemas | ídem |
| Validador de documentación | 0 problemas (49 casos de uso, 202 criterios, 53 RF) | ídem |

El resultado de cada una de las pruebas está en [resultados-por-prueba.csv](evidencias/resultados-por-prueba.csv).

### Pruebas de backend por aplicación

| Aplicación | Pruebas | Aplicación | Pruebas |
|---|---|---|---|
| `pedidos` | 119 | `cuentas` | 70 |
| `catalogos` | 103 | `reportes` | 49 |
| `mantenimiento` | 102 | `notificaciones` | 41 |
| `despachos` | 71 | `auditoria` | 30 |
| `atencion` | 70 | `common` | 27 |

### Criterios de aceptación

202 criterios vigentes: **201 con prueba aprobada** y **1 sin ejecutar** (HU02 CA1.6, requiere usuarios). Detalle en [los casos de prueba](02-casos-de-prueba.md).

De esos 201, 186 ya tenían una prueba que los citaba; 14 se comprobaron con las pruebas complementarias y 1 (HU04 CA8.3) quedaba cubierto por una prueba de HU02.

## 3. Base de datos frente al diseño (D07)

Comparación del esquema instalado con los scripts del diseño ([d07.log](evidencias/d07.log)). No hay diferencias de tablas, columnas ni comportamiento. Las diferencias de escritura son:

- 299 comentarios de columnas y tablas que no se crean (documentado, ADR-20).
- `statement_timestamp()` en lugar de `now()` y `chofer.dni varchar(8)` en lugar de `char(8)` (documentado).
- 13 restricciones CHECK y 1 índice parcial escritos de otra forma equivalente; el ADR-20 solo menciona 2 (incidente INC-25).
- La vista `v_pedido_resumen` no se crea (P-19).

## 4. Requerimientos no funcionales

| RNF | Qué pide | Resultado | Evidencia o motivo |
|---|---|---|---|
| 01 | Pedido de 5 ítems en < 3 min | **No ejecutado** | Requiere usuarios |
| 02 | Español, ≤ 3 datos obligatorios por ítem, controles ≥ 44×44 px | **No cumple en parte** | Español y 3 datos obligatorios: sí. Hay controles menores de 44 px (INC-22) |
| 03 | Pantallas validadas con prototipos antes de construir | **Sin evidencia en el repositorio** | Existe el prototipo (D05); no hay acta de validación |
| 04 | 95 % de listados de ≤ 20 registros en < 3 s con la red satelital | **Cumple en la simulación** (2,0 a 2,2 s en 3G) | §5. Falta medir con la red real |
| 05 | Paginación, imágenes ≤ 1 MB, respuestas acotadas | **No cumple en parte** | Listas paginadas e imágenes comprimidas (con pruebas): sí. La bandeja de la oficina no está paginada (INC-21) |
| 06 | Ningún pedido perdido ni duplicado sin conexión | **Cumple** | Pruebas automáticas y prueba en navegador (§6) |
| 07 | Respaldos diarios y restauración | **No implementado** | Corresponde a HT03 |
| 08 | Disponibilidad ≥ 99 % | **No ejecutado** | Sin servidor publicado |
| 09 | HTTPS | **No ejecutado** | Configurado en `settings/production.py`; sin servidor publicado |
| 10 | Contraseñas cifradas | **Cumple** | Las 17 contraseñas guardadas usan `pbkdf2_sha256` ([rnf.log](evidencias/rnf.log)) |
| 11 | Control por perfil en el servidor | **Cumple** | 11 rutas protegidas responden 401 sin sesión; pruebas 403 por perfil |
| 12 | Auditoría de solo inserción | **Cumple** | La cuenta de la API recibe «permission denied» al modificar o borrar |
| 13 | Datos personales de conductores solo para autorizados | **Cumple en la prueba** | `test_hu05_ca1_5_la_unidad_minera_ve_el_nombre_y_no_el_dni_ni_el_telefono`. Falta revisión legal (Ley 29733) |
| 14 | Chrome Android, Safari iPhone y escritorio | **Cumple en parte verificada** | Escritorio y anchos de teléfono en Chrome; acceso e inicio en Safari (simulador). Falta un Android y un iPhone reales |
| 15 | Guiar la instalación en iPhone para los avisos | **Cumple la guía** | [captura](capturas/iphone-inicio-unidad-minera.png). El aviso push real no se probó |
| 16 | Local y nube sin cambios de código | **Cumple en local** | Nube pendiente (HT03) |
| 17 | Base de datos independiente | **Cumple** (inspección) | Esquema propio `pedidos` |
| 18 | No gestiona pesaje ni ingresos de mineral | **Cumple** (inspección) | No hay tablas ni pantallas de pesaje |
| 19 | Capas, SOLID y pruebas | **Cumple** | Prueba de dependencias entre apps; cobertura 98 % |
| 20 | Commits convencionales e incidentes registrados | **Cumple en parte** | 80 de 82 commits (INC-26); [registro](04-registro-de-incidentes.md) |
| 21 | API documentada con OpenAPI | **Cumple** | Esquema válido sin avisos: 90 rutas y 104 operaciones |
| 22 | Sesión con vencimiento y bloqueo a los 5 intentos | **Cumple** | Pruebas de HU01 CA1.3 y CA1.5 |

## 5. Rendimiento

Base con 1000 pedidos de 3 ítems, servidor de desarrollo sin compresión.

### Red local (60 solicitudes por lista, milisegundos)

| Lista | Mediana | P95 | Máximo |
|---|---|---|---|
| Pedidos (unidad minera), 20 filas | 15 | 16 | 40 |
| Pedidos, página 30 | 16 | 18 | 63 |
| Ítems en almacén | 10 | 11 | 11 |
| Notificaciones | 8 | 9 | 10 |
| Auditoría | 8 | 9 | 10 |
| Despachos | 13 | 15 | 17 |
| Indicadores | 259 | 319 | 464 |
| **Bandeja de la oficina (sin paginar)** | **321** | **392** | **469** |

Registro: [rendimiento.log](evidencias/rendimiento.log).

### Red limitada en el navegador (método del D06 §15.2; mediana de 5, segundos)

| Lista | 3G (2000 ms, 400 kbit/s) | 3G rápida (563 ms, 1,44 Mbit/s) | Tamaño |
|---|---|---|---|
| Pedidos (mina u oficina) | 2,1 – 2,2 | 0,6 | 7 KB |
| Auditoría | 2,2 | 0,6 | 8 KB |
| Despachos | 2,1 | 0,6 | 3 KB |
| Indicadores | 2,1 | 0,6 | 1 KB |
| **Bandeja de la oficina** | **27,3** | **7,6** | **1235 KB** |

La bandeja se midió con 1000 pedidos sin leer: es un escenario de carga, no el uso esperado. Comprimida ocuparía unos 36 KB; el servidor publicado aún no existe para medirlo. Registro: [rendimiento-red-limitada.log](evidencias/rendimiento-red-limitada.log).

## 6. Recorrido de la interfaz

| Prueba | Resultado |
|---|---|
| 108 mediciones (pantallas × 1280, 768 y 360 px, tres perfiles) | Sin desbordes horizontales. Único error de consola: el 401 esperado antes de iniciar sesión ([datos](evidencias/recorrido-de-pantallas.json)) |
| Controles táctiles a 360 px | 45 controles distintos menores de 44×44 px: filtros (~31 px de alto), «Limpiar filtros», enlaces «volver» (18 px), «Ver el detalle del evento» en auditoría, casillas |
| Guardar un pedido sin conexión y recuperar la señal | Se envía una sola vez; pulsar «Enviar» después no lo duplica |
| Borradores sin conexión | El borrador aparece como «Se enviará solo» y sale al volver la señal |
| Guía de despacho (impresión a PDF) | Una hoja A4 con código, dirección, vehículo, conductor, salida, bultos, ítems y firmas ([PDF](evidencias/guia-de-despacho-demo.pdf)). La razón social está incompleta (INC-23) |
| Exportar a Excel los 5 reportes | Archivos abiertos con `openpyxl`: encabezados y datos correctos. No se abrieron en Microsoft Excel |
| Safari en iPhone 17 (simulador) | Carga, inicia sesión y muestra el inicio de la unidad minera con la guía de instalación |

**Observaciones de la prueba:** sin conexión, si la pantalla de destino aún no se había descargado, el formulario no navega (con el servidor de desarrollo; el pedido igual se guarda). No se probó la versión de producción con *service worker*.

## 7. Conclusión

El sistema se instala desde cero y pasa todas sus pruebas automáticas. No se encontró ningún defecto de severidad alta abierto. **No está listo para declararse aceptado:** falta la prueba con usuarios, el despliegue con respaldos y HTTPS, los avisos en teléfonos reales y la corrección de los incidentes abiertos.
