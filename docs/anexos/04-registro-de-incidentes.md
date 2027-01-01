# Anexo 04 · Registro de incidentes

Insumo para el documento D10 (RNF20). Solo contiene errores que ocurrieron y quedaron registrados en el historial de Git, en las hojas de `docs/plan-de-trabajo/avance/` o en la sesión de pruebas del 30/12/2026.

- **Severidad:** clasificación propuesta (ver el [plan](01-plan-de-pruebas.md) §7); no la asignó ningún usuario.
- **Corrección:** el hash es el del commit propio de la corrección. «En el módulo» significa que se corrigió antes de confirmar el módulo, sin commit aparte.
- Ningún incidente lo reportó un usuario: el sistema aún no está en uso.

## Resumen

| Estado | Alta | Media | Baja | Total |
|---|---|---|---|---|
| Cerrado | 3 | 12 | 5 | 20 |
| Abierto | 0 | 3 | 4 | 7 |

## Cerrados

| ID | Fecha | Módulo | Severidad | Detectado en | Incidente | Causa | Corrección |
|---|---|---|---|---|---|---|---|
| INC-01 | 17/12 | M01 | Baja | Newman | La colección de Postman hacía `POST` sin barra final y la API respondía 500 (59 comprobaciones fallidas) | La URL se armaba sin la barra final | Se corrigió el generador de la colección. En el módulo |
| INC-02 | 17/12 | M01 | Alta | Recorrido en navegador | El inicio de sesión respondía 403 | El servidor de Angular reenvía con otro `Host` y Django rechazaba el origen | `CSRF_TRUSTED_ORIGINS` solo en desarrollo. En el módulo |
| INC-03 | 17/12 | M01 | Alta | Recorrido en navegador | El armazón de la aplicación no se dibujaba | Una expresión `??` dentro de `track` rompe el compilador de Angular 17.3 | `track $index`. En el módulo |
| INC-04 | 17/12 | M01 | Media | Recorrido a 360 y 768 px | La tabla de usuarios se cortaba y se perdían las acciones | Tabla de seis columnas sin adaptación | Hasta 1100 px cada fila es una tarjeta. En el módulo |
| INC-05 | 18/12 | M01 | Media | Revisión del código | Código difícil de leer y sin las reglas del proyecto | No se habían leído completas las guías antes de programar | Refactor del módulo 1 y comprobación automática `make legibilidad` |
| INC-06 | 19/12 | M02 | Baja | Revisión del código | El texto de un conductor usaba un campo inexistente | Error al escribir el modelo | En el módulo |
| INC-07 | 21/12 | M02 | Alta | Revisión de `main` | El frontend del módulo 2 llegó a `main` sin su backend | El PR del backend no se había integrado | PR #36 |
| INC-08 | 21/12 | M03 | Media | Pruebas de auditoría | Los eventos de parámetros y del primer Administrador no eran aptos para auditarse | El evento no traía los datos que la auditoría exige | `c6d0f36` |
| INC-09 | 21/12 | M03 | Media | Recorrido | La auditoría mostraba referencias poco legibles y sin valores anteriores | Datos incompletos en cada registro | `777b0ff` |
| INC-10 | 21/12 | M01 | Media | Recorrido | El filtro de usuarios activos no se aplicaba cuando llegaba `is_active=1` | Solo se reconocía otro formato del valor | `7058bce` |
| INC-11 | 21/12 | M01 | Baja | Recorrido | El cambio de contraseña mostraba tres campos en fila | Estilo del formulario | `e512221` |
| INC-12 | 21/12 | M02 | Media | Recorrido del módulo 4 | La barra inferior del teléfono no quedaba fija en pantallas largas (venía del módulo 1) | Estilo del armazón | `c516ef7` |
| INC-13 | 21/12 | M02 | Media | Recorrido | La cantidad vacía no se marcaba en rojo; los diálogos sin estilo de campos; una tarjeta se desbordaba | El bloque del ítem no sabía que se intentó enviar; estilos no aplicados en diálogos | En el módulo |
| INC-14 | 21/12 | M03 | Media | Revisión de las restricciones | Un ítem reemplazado y luego postergado fallaba al reactivarse (`ck_pedido_item_05`) | La regla de la base no contemplaba ese camino | Corregido con una prueba nueva. En el módulo |
| INC-15 | 21/12 | M03 | Media | Recorrido a 360 y 768 px | Títulos montados sobre la etiqueta «Urgente», botones «Comprado» y «Reevaluar» cortados, campos «Cantidad» y «Unidad» truncados | Estilos | En el módulo |
| INC-16 | 22/12 | M06 | Media | Comparación con el D07 | Cuatro columnas de mantenimiento no coincidían con el diseño | Se escribieron a partir de un resumen y no del SQL | Se corrigieron leyendo el SQL. En el módulo |
| INC-17 | 22/12 | M04 | Media | Pruebas del frontend | La cantidad a despachar no pasaba la validación | El campo numérico entrega un número y se esperaba texto | Campo de texto con teclado decimal. En el módulo |
| INC-18 | 22/12 | M07 | Media | Recorrido | El número de avisos sin leer en la campana era invisible | Faltaban temas de Material (`badge`, `checkbox`, `progress-spinner`) | En el módulo |
| INC-19 | 22/12 | M05 | Baja | Recorrido a 360 px | Lista de recibidos aplastada, ícono cortado y comentario sin rótulo | Estilos | En el módulo |
| INC-20 | 22/12 | M08, M09 | Baja | Recorrido | Huecos por avisos vacíos, íconos y filas apretadas, borde doble en una pantalla | Estilos | En el módulo |

## Abiertos al 30/12/2026

| ID | Módulo | Severidad | Detectado en | Incidente | Causa | Corrección propuesta |
|---|---|---|---|---|---|---|
| INC-21 | M03 | Media | Prueba de rendimiento | La bandeja de la oficina devuelve todos los pedidos pendientes: con 1000 sin leer son 1,2 MB y 27 s en 3G (RNF04, RNF05) | `apps/atencion/views/bandeja.py` no pagina los grupos | Paginar o limitar cada grupo y comprimir las respuestas en el servidor |
| INC-22 | Todos | Media | Recorrido a 360 px | Filtros, enlaces «volver», «Limpiar filtros», casillas y el botón de detalle de auditoría miden menos de 44×44 px (RNF02) | Estilos compartidos | Subir la altura táctil en los estilos globales |
| INC-23 | M04 | Media | Revisión de la guía impresa | La guía dice «CONSMIN E.I.R.L.» y el glosario exige «CONSMIN E.I.R.L.TDEA» (D03 §13) | Texto fijo en `dialogo-guia.component.html` | Corregir el texto y añadir su prueba |
| INC-24 | M01 | Baja | Recorrido | Parámetros muestra «Valores pendientes de confirmación con la gerencia», y el D03 §13 ya los cerró | Aviso no retirado | Quitar el aviso, si no hay otro valor por confirmar |
| INC-25 | Documentación | Baja | Comparación con el D07 | El ADR-20 menciona 2 restricciones escritas de otra forma y son 13 CHECK y 1 índice (sin efecto en el comportamiento) | Documentación incompleta | Completar el ADR-20 |
| INC-26 | Git | Baja | Revisión del historial | 2 de 82 commits no siguen el formato convencional (`dfba529`, `f58a49e`) | Commits manuales | No se corrige: reescribir el historial publicado no conviene |
| INC-27 | M02 | Baja | Pruebas complementarias | HU02 CA4.3 promete «las mismas acciones» en un pedido registrado por la oficina, pero nace leído y sus ítems ya no se pueden editar (CA4.2, CA5.1) | Dos criterios del documento se contradicen; el programa sigue CA4.2 | Decidirlo (P-20 en `docs/pendientes.md`) |

## Trabajo pendiente que no es un incidente

Respaldos, despliegue y HTTPS (HT03); decisiones por confirmar P-15 a P-19; aceptación por los usuarios.
