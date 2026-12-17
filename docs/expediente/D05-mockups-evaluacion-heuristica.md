# D05 – Mockups de media fidelidad y evaluación heurística

> Fuente: versión final del expediente técnico (DOCX del 16/12/2026), convertida a Markdown sin cambiar el contenido. Las imágenes están en `img/D05/`. Si este texto y el DOCX difieren, manda el DOCX.

## 1. DATOS GENERALES DEL DOCUMENTO

| **Nombre del proyecto**         | Sistema web de gestión de requerimientos y despachos entre la unidad minera y la oficina administrativa                                               |
|---------------------------------|-------------------------------------------------------------------------------------------------------------------------------------------------------|
| **Documento**                   | Prototipos de media fidelidad y evaluación heurística de UX/UI                                                                                        |
| **Empresa**                     | Construcción y Minería E.I.R.L.TDEA – CONSMIN E.I.R.L.TDEA                                                                                            |
| **Patrocinador**                | Gerencia General – Rubén Omonte Veramendi                                                                                                             |
| **Responsable del proyecto**    | Adler Clin Omonte Sánchez                                                                                                                             |
| **Fase del proyecto**           | Diseño (30/11/2026 – 16/12/2026)                                                                                                                      |
| **Fecha de emisión**            | Miércoles 16 de diciembre de 2026                                                                                                                     |
| **Documentos de referencia**    | D01 – Acta de inicio; D02 – Diagnóstico del proceso; D03 – Especificación de requerimientos de software; D04 – Product backlog e historias de usuario |
| **Prototipo de alta fidelidad** | Prototipo navegable «CONSMIN · Pedidos y despachos mina–oficina» (HTML, versión 1797384650-9e47)                                                      |
| **Herramientas**                | draw.io (fuentes .drawio), exportación PNG, Word y PDF                                                                                                |
| **Código del documento**        | D05 – Prototipos (mockups) · Versión 1.0                                                                                                              |

### 1.1. Control de versiones

| **Versión** | **Fecha**  | **Autor**            | **Descripción**                                                                                                                               |
|-------------|------------|----------------------|-----------------------------------------------------------------------------------------------------------------------------------------------|
| 1.0         | 16/12/2026 | Adler Omonte Sánchez | Versión inicial: 33 prototipos de media fidelidad, flujo de navegación, evaluación heurística del prototipo de alta fidelidad y trazabilidad. |

## 2. INTRODUCCIÓN

### 2.1. Propósito

El presente documento corresponde al entregable D05 del proyecto. Reúne los prototipos de media fidelidad del sistema, dibujados en draw.io a partir del prototipo navegable de alta fidelidad, y la evaluación de ese prototipo con heurísticas de usabilidad y criterios de accesibilidad. Su fin es que la interfaz se construya en los sprints con una estructura acordada y con los problemas de usabilidad ya corregidos.

### 2.2. Alcance

Se documentan 33 pantallas: 31 de escritorio y 2 de teléfono, para los perfiles Personal de Unidad Minera, Personal de Oficina y Administrador. Cubren las 10 historias de usuario del D04 y sus requerimientos funcionales del D03. La evaluación se hizo sobre el tema claro del prototipo de alta fidelidad; el tema oscuro y el comportamiento en tabletas se revisarán en el Sprint 0.

### 2.3. Referencias

- D04 – Product backlog e historias de usuario, versión final (10 historias, 188 puntos).
- D03 – Especificación de requerimientos de software, versión 1.0 (RF01–RF54).
- Nielsen, J. (1994). 10 Usability Heuristics for User Interface Design. Nielsen Norman Group.
- W3C (2018). Web Content Accessibility Guidelines (WCAG) 2.1, nivel AA.
- ISO 9241-110:2020. Ergonomía de la interacción persona-sistema: principios de interacción.

## 3. METODOLOGÍA: MEDIA Y ALTA FIDELIDAD

El diseño de la interfaz se trabajó en dos niveles complementarios:

| **Aspecto**        | **Media fidelidad (este documento)**                   | **Alta fidelidad (prototipo navegable)**                       |
|--------------------|--------------------------------------------------------|----------------------------------------------------------------|
| Propósito          | Acordar estructura, contenido y flujo de cada pantalla | Validar el aspecto final y la interacción con datos de ejemplo |
| Representación     | Escala de grises, bloques y textos reales              | Colores, tipografía, iconos, temas claro y oscuro              |
| Herramienta        | draw.io (.drawio) y exportación PNG                    | Página web interactiva (HTML, CSS y JavaScript)                |
| Interacción        | Estática; los modales se muestran abiertos             | Navegable, con estados sin conexión y perfiles                 |
| Uso en el proyecto | Referencia de maquetación para Angular                 | Referencia visual y de comportamiento                          |

### 3.1. Procedimiento

1\. Se recorrió el prototipo de alta fidelidad por perfil y se inventariaron sus pantallas, rutas y estados.
2\. Cada pantalla se redibujó en media fidelidad (lienzo de 1280 px para escritorio y 390 px para teléfono) conservando la estructura, los textos y los datos de ejemplo.
3\. Se exportó cada fuente .drawio a PNG y se revisó visualmente.
4\. Se evaluó el prototipo de alta fidelidad con las 10 heurísticas de Nielsen, WCAG 2.1 AA (contraste calculado con los colores del código), tamaño de objetivos táctiles, estados sin conexión y retroalimentación.
5\. Se vinculó cada pantalla con las historias del D04 y los requerimientos del D03.

*Las capturas del prototipo de alta fidelidad no se incluyen como imágenes en esta versión: el entorno donde se elaboró el documento no pudo abrir el prototipo en un navegador. La evaluación se basa en el código fuente del prototipo (estilos, textos y comportamiento) y se puede contrastar abriendo el prototipo.*

## 4. INVENTARIO DE PANTALLAS

| **ID** | **Pantalla**                       | **Perfil**    | **Ruta**                  | **HU**                 |
|--------|------------------------------------|---------------|---------------------------|------------------------|
| W01    | Inicio de sesión                   | Todos         | Acceso (sin ruta)         | HU01                   |
| W02    | Inicio · Personal de Unidad Minera | Unidad minera | \#/inicio                 | HU02, HU03, HU06       |
| W03    | Inicio · Personal de Oficina       | Oficina       | \#/inicio                 | HU03, HU04, HU08       |
| W04    | Inicio · Administrador             | Administrador | \#/inicio                 | HU09, HU10             |
| W05    | Nuevo pedido                       | Unidad minera | \#/nuevo                  | HU02                   |
| W06    | Borradores en este teléfono        | Unidad minera | \#/borradores             | HU02                   |
| W07    | Pedidos                            | Todos         | \#/pedidos                | HU02, HU09             |
| W08    | Detalle del pedido · Unidad minera | Unidad minera | \#/pedidos/PED-…          | HU02, HU03, HU04       |
| W09    | Detalle del pedido · Oficina       | Oficina       | \#/pedidos/PED-…          | HU03, HU04             |
| W10    | Modal «Decidir la atención»        | Oficina       | \#/pedidos/PED-… (modal)  | HU04                   |
| W11    | Bandeja de pendientes              | Oficina       | \#/bandeja                | HU03, HU04, HU06, HU08 |
| W12    | Mis encargos                       | Oficina       | \#/compras                | HU04                   |
| W13    | Bandeja de no enviados             | Oficina       | \#/noenviados             | HU04                   |
| W14    | Pedido por llamada                 | Oficina       | \#/nuevo                  | HU04                   |
| W15    | Despachos                          | Todos         | \#/despachos              | HU05                   |
| W16    | Nuevo despacho                     | Oficina       | \#/despachos/nuevo        | HU05                   |
| W17    | Guía de despacho                   | Oficina       | \#/guia (modal A4)        | HU05                   |
| W18    | Detalle de despacho en tránsito    | Todos         | \#/despachos/DES-…        | HU05, HU06             |
| W19    | Recepción en la unidad minera      | Unidad minera | \#/recepcion              | HU06                   |
| W20    | Modal «Confirmar la recepción»     | Unidad minera | \#/recepcion (modal)      | HU06                   |
| W21    | Vehículos                          | Oficina       | \#/vehiculos              | HU05                   |
| W22    | Mantenimiento                      | Todos         | \#/mantenimiento          | HU07                   |
| W23    | Reportar falla                     | Unidad minera | \#/mantenimiento/reportar | HU07                   |
| W24    | Orden de mantenimiento             | Oficina       | \#/mantenimiento/MAN-…    | HU07                   |
| W25    | Notificaciones                     | Todos         | \#/notificaciones         | HU08                   |
| W26    | Búsqueda                           | Todos         | \#/buscar?q=              | HU09                   |
| W27    | Reportes e indicadores             | Administrador | \#/reportes               | HU10                   |
| W28    | Auditoría                          | Administrador | \#/auditoria              | HU09                   |
| W29    | Usuarios                           | Administrador | \#/usuarios               | HU01                   |
| W30    | Catálogos                          | Administrador | \#/catalogos              | HU01                   |
| W31    | Parámetros                         | Administrador | \#/parametros             | HU01, HU08             |
| W32    | Móvil · Inicio de la unidad minera | Unidad minera | \#/inicio (≤760 px)       | HU02, HU03, HU06       |
| W33    | Móvil · Nuevo pedido sin conexión  | Unidad minera | \#/nuevo (≤760 px)        | HU02                   |

## 5. FLUJO DE NAVEGACIÓN

La ruta principal va del pedido en la unidad minera a su lectura y decisión en la oficina, la compra o separación en almacén, el despacho con su guía y la confirmación de la recepción. Las consultas y los faltantes regresan a la unidad minera; el mantenimiento sigue su propio ciclo por etapas.

![Figura 1. Flujo de navegación principal por perfil](img/D05/figura-01-flujo-de-navegacion-principal-por-perfil.png)

Figura 1. Flujo de navegación principal por perfil

*Fuente: D05-F01-flujo-de-navegacion.drawio*

### 5.1. Navegación por perfil

| **Perfil**                | **Menú lateral (escritorio)**                                                                                                                                 | **Barra inferior (teléfono)**                   |
|---------------------------|---------------------------------------------------------------------------------------------------------------------------------------------------------------|-------------------------------------------------|
| Personal de Unidad Minera | Inicio, Pedidos, Nuevo pedido, Borradores, Recepción, Despachos, Mantenimiento; Ayuda: Notificaciones                                                         | Inicio, Pedidos, + Nuevo pedido, Recepción, Más |
| Personal de Oficina       | Atención: Inicio, Bandeja de pendientes, Pedidos, Mis encargos, No enviados, Despachos, Mantenimiento; Gestión: Pedido por llamada, Vehículos, Notificaciones | Inicio, Bandeja, + Despacho, Pedidos, Más       |
| Administrador             | Consulta: Inicio, Pedidos, Despachos, Mantenimiento, Reportes; Administración: Usuarios, Catálogos, Vehículos, Parámetros, Auditoría, Notificaciones          | —                                               |

## 6. GUÍA VISUAL DE LA ALTA FIDELIDAD

Valores tomados del código del prototipo. Los wireframes los traducen a escala de grises; la implementación en Angular debe usar estos valores como variables de diseño, con los ajustes de la sección 10.

| **Elemento**                             | **Valor**                                                                                    | **Uso**                                               |
|------------------------------------------|----------------------------------------------------------------------------------------------|-------------------------------------------------------|
| Fondo / superficie                       | \#F2F1EE / \#FFFFFF                                                                          | Fondo de página y tarjetas                            |
| Texto principal / secundario / terciario | \#1C1A17 / \#5E5A53 / \#8B867D                                                               | Títulos y cuerpo / apoyo / textos tenues              |
| Acento (dorado)                          | \#E4A844 (hover \#D39731)                                                                    | Botón primario con texto oscuro, botón central y foco |
| Enlace                                   | \#8A5A12                                                                                     | Enlaces y pestaña activa                              |
| Estados                                  | Verde \#2E7D32, naranja \#A15C00, rojo \#B3261E, azul \#1F5FA8, café \#7A4F24, gris \#5E5A53 | Etiquetas de estado con fondo teñido                  |
| Bordes                                   | \#E1DDD4 tarjetas, \#CFC9BE campos                                                           | Separación de bloques y campos                        |
| Tipografía                               | Texto 15 px en campos; 13 y 12 px apoyo; títulos 26 px                                       | Jerarquía                                             |
| Controles                                | Botón 38 px (pequeño 30, grande 46); campo 40 px; icono 36 px                                | Tamaños de escritorio                                 |
| Diseño adaptable                         | Punto de quiebre 760 px; barra inferior de 5 pestañas                                        | Teléfono de la unidad minera                          |
| Accesibilidad presente                   | Foco visible, movimiento reducido, 12 aria-label, 4 role=alert, 1 aria-live                  | Base a mantener                                       |

## 7. PROTOTIPOS DE MEDIA FIDELIDAD

Cada figura muestra la estructura de una pantalla en escala de grises. Los bloques punteados señalan áreas de error o ayuda; el gris oscuro marca la acción principal y el estado seleccionado. La fuente editable de cada figura es el archivo .drawio indicado debajo de ella.

### 7.1. W01 – Inicio de sesión

**Perfil:** Todos · **Ruta:** Acceso (sin ruta) · **Historias:** HU01 · **Requerimientos:** RF01–RF03.

Acceso con usuario y contraseña. El área de error informa los intentos restantes desde el tercer fallo y la cuenta se bloquea al quinto. Los usuarios de demostración agrupados por perfil y el enlace «Restablecer datos» solo existen en el prototipo.

![Figura 2. W01 – Inicio de sesión](img/D05/figura-02-w01-inicio-de-sesion.png)

Figura 2. W01 – Inicio de sesión

*Fuente: D05-W01-inicio-de-sesion.drawio*

### 7.2. W02 – Inicio · Personal de Unidad Minera

**Perfil:** Unidad minera · **Ruta:** \#/inicio · **Historias:** HU02, HU03, HU06 · **Requerimientos:** RF05, RF14, RF29.

Saludo, aviso de borradores pendientes de envío, cuatro indicadores (pedidos en curso, por recibir, consultas de la oficina y equipos fuera de operación), las consultas que esperan respuesta, la carga en camino con su botón «Confirmar recepción», los pedidos recientes y el seguimiento del último pedido.

![Figura 3. W02 – Inicio · Personal de Unidad Minera](img/D05/figura-03-w02-inicio-personal-de-unidad-minera.png)

Figura 3. W02 – Inicio · Personal de Unidad Minera

*Fuente: D05-W02-inicio-p-mina.drawio*

### 7.3. W03 – Inicio · Personal de Oficina

**Perfil:** Oficina · **Ruta:** \#/inicio · **Historias:** HU03, HU04, HU08 · **Requerimientos:** RF14–RF16, RF42, RF43.

Alerta de pedido sin leer fuera de plazo, indicadores de pedidos sin leer, ítems sin decisión, encargos propios y ítems por despachar; lista de lo más urgente, encargos, despachos en tránsito y equipos en mantenimiento.

![Figura 4. W03 – Inicio · Personal de Oficina](img/D05/figura-04-w03-inicio-personal-de-oficina.png)

Figura 4. W03 – Inicio · Personal de Oficina

*Fuente: D05-W03-inicio-p-oficina.drawio*

### 7.4. W04 – Inicio · Administrador

**Perfil:** Administrador · **Ruta:** \#/inicio · **Historias:** HU09, HU10 · **Requerimientos:** RF44–RF53.

Indicadores I1, I2, I5 e I7, pedidos por estado y actividad reciente. Se aclara que el administrador consulta y configura, pero no registra pedidos ni decide su atención.

![Figura 5. W04 – Inicio · Administrador](img/D05/figura-05-w04-inicio-administrador.png)

Figura 5. W04 – Inicio · Administrador

*Fuente: D05-W04-inicio-administrador.drawio*

### 7.5. W05 – Nuevo pedido

**Perfil:** Unidad minera · **Ruta:** \#/nuevo · **Historias:** HU02 · **Requerimientos:** RF05–RF09.

Cabecera con tipo de pedido (Regular, Semanal de víveres, Urgente), fecha en que se necesita, frente o área y observación. Editor de ítems con descripción, cantidad, unidad y categoría obligatorias o sugeridas, y «Más detalles» opcional (uso, marca, medida, fotografía). Barra fija con «Guardar borrador» y «Enviar pedido».

![Figura 6. W05 – Nuevo pedido](img/D05/figura-06-w05-nuevo-pedido.png)

Figura 6. W05 – Nuevo pedido

*Fuente: D05-W05-nuevo-pedido.drawio*

### 7.6. W06 – Borradores en este teléfono

**Perfil:** Unidad minera · **Ruta:** \#/borradores · **Historias:** HU02 · **Requerimientos:** RF09, RF10.

Estado sin conexión: barra superior oscura y botón «Enviar ahora» desactivado. Cada borrador muestra tipo, ítems, fecha de guardado e identificador del dispositivo, con «Editar» y «Descartar».

![Figura 7. W06 – Borradores en este teléfono](img/D05/figura-07-w06-borradores-en-este-telefono.png)

Figura 7. W06 – Borradores en este teléfono

*Fuente: D05-W06-borradores.drawio*

### 7.7. W07 – Pedidos

**Perfil:** Todos · **Ruta:** \#/pedidos · **Historias:** HU02, HU09 · **Requerimientos:** RF11, RF44, RF45.

Listado con búsqueda, filtros por estado y tipo, y tabla con código, solicitante, tipo, fechas, ítems, primera lectura y estado calculado. Paginación al pie.

![Figura 8. W07 – Pedidos](img/D05/figura-08-w07-pedidos.png)

Figura 8. W07 – Pedidos

*Fuente: D05-W07-pedidos.drawio*

### 7.8. W08 – Detalle del pedido · Unidad minera

**Perfil:** Unidad minera · **Ruta:** \#/pedidos/PED-… · **Historias:** HU02, HU03, HU04 · **Requerimientos:** RF11–RF15, RF19.

Encabezado con etiqueta de urgencia, resumen de estados por ítem, confirmación de lectura, tabla de ítems con decisión y responsables, botón para responder la consulta, línea de tiempo y despachos del pedido.

![Figura 9. W08 – Detalle del pedido · Unidad minera](img/D05/figura-09-w08-detalle-del-pedido-unidad-minera.png)

Figura 9. W08 – Detalle del pedido · Unidad minera

*Fuente: D05-W08-detalle-del-pedido-p-mina.drawio*

### 7.9. W09 – Detalle del pedido · Oficina

**Perfil:** Oficina · **Ruta:** \#/pedidos/PED-… · **Historias:** HU03, HU04 · **Requerimientos:** RF14–RF17.

Al abrirse se registra la lectura (aviso emergente). Cada ítem tiene «Decidir la atención»; acciones de despachar y anular, línea de tiempo y lecturas en la oficina.

![Figura 10. W09 – Detalle del pedido · Oficina](img/D05/figura-10-w09-detalle-del-pedido-oficina.png)

Figura 10. W09 – Detalle del pedido · Oficina

*Fuente: D05-W09-detalle-del-pedido-p-oficina.drawio*

### 7.10. W10 – Modal «Decidir la atención»

**Perfil:** Oficina · **Ruta:** \#/pedidos/PED-… (modal) · **Historias:** HU04 · **Requerimientos:** RF16–RF22.

Siete decisiones (Comprar, Stock de almacén, Parcial, Reemplazo, Postergar, Consultar, No enviar) con su explicación, selección de responsables y área de error. Los campos cambian según la decisión.

![Figura 11. W10 – Modal «Decidir la atención»](img/D05/figura-11-w10-modal-decidir-la-atencion.png)

Figura 11. W10 – Modal «Decidir la atención»

*Fuente: D05-W10-modal-decidir-la-atencion.drawio*

### 7.11. W11 – Bandeja de pendientes

**Perfil:** Oficina · **Ruta:** \#/bandeja · **Historias:** HU03, HU04, HU06, HU08 · **Requerimientos:** RF14–RF16, RF31, RF43.

Trabajo de la oficina ordenado por urgencia y antigüedad: sin leer, sin decisión, consultas respondidas, en consulta, postergados que vencen y faltantes por resolver.

![Figura 12. W11 – Bandeja de pendientes](img/D05/figura-12-w11-bandeja-de-pendientes.png)

Figura 12. W11 – Bandeja de pendientes

*Fuente: D05-W11-bandeja-de-pendientes.drawio*

### 7.12. W12 – Mis encargos

**Perfil:** Oficina · **Ruta:** \#/compras · **Historias:** HU04 · **Requerimientos:** RF18, RF23.

Ítems asignados para comprar o separar. «Comprado» abre un modal con fecha y hora, monto y proveedor opcionales; el ítem pasa a almacén.

![Figura 13. W12 – Mis encargos](img/D05/figura-13-w12-mis-encargos.png)

Figura 13. W12 – Mis encargos

*Fuente: D05-W12-mis-encargos.drawio*

### 7.13. W13 – Bandeja de no enviados

**Perfil:** Oficina · **Ruta:** \#/noenviados · **Historias:** HU04 · **Requerimientos:** RF22.

Ítems que no se enviarán, con motivo, comentario, quién decidió y «Reevaluar» (reabre el pedido si estaba cerrado).

![Figura 14. W13 – Bandeja de no enviados](img/D05/figura-14-w13-bandeja-de-no-enviados.png)

Figura 14. W13 – Bandeja de no enviados

*Fuente: D05-W13-bandeja-de-no-enviados.drawio*

### 7.14. W14 – Pedido por llamada

**Perfil:** Oficina · **Ruta:** \#/nuevo · **Historias:** HU04 · **Requerimientos:** RF20.

Registro a nombre del solicitante con canal de origen; queda como leído por quien lo registra (RN20). Usa el mismo editor de ítems del nuevo pedido.

![Figura 15. W14 – Pedido por llamada](img/D05/figura-15-w14-pedido-por-llamada.png)

Figura 15. W14 – Pedido por llamada

*Fuente: D05-W14-pedido-por-llamada.drawio*

### 7.15. W15 – Despachos

**Perfil:** Todos · **Ruta:** \#/despachos · **Historias:** HU05 · **Requerimientos:** RF24, RF27.

Listado con filtro segmentado (Todos, En tránsito, Recibidos, Anulados) y tabla con código, sentido, vehículo, conductor, salida, llegada, carga y estado.

![Figura 16. W15 – Despachos](img/D05/figura-16-w15-despachos.png)

Figura 16. W15 – Despachos

*Fuente: D05-W15-despachos.drawio*

### 7.16. W16 – Nuevo despacho

**Perfil:** Oficina · **Ruta:** \#/despachos/nuevo · **Historias:** HU05 · **Requerimientos:** RF24–RF26, RF54.

Sentido del viaje, vehículo, conductor y salida; ítems en almacén agrupados por pedido con cantidad parcial; equipos que viajan, bultos y observación; motivo del viaje sin carga. Barra fija «Registrar y generar guía».

![Figura 17. W16 – Nuevo despacho](img/D05/figura-17-w16-nuevo-despacho.png)

Figura 17. W16 – Nuevo despacho

*Fuente: D05-W16-nuevo-despacho.drawio*

### 7.17. W17 – Guía de despacho

**Perfil:** Oficina · **Ruta:** \#/guia (modal A4) · **Historias:** HU05 · **Requerimientos:** RF26.

Vista imprimible: logo y razón social, código, datos del viaje, tabla de ítems con columna «Verificado», observaciones y firmas de entrega, conductor y recepción.

![Figura 18. W17 – Guía de despacho](img/D05/figura-18-w17-guia-de-despacho.png)

Figura 18. W17 – Guía de despacho

*Fuente: D05-W17-guia-de-despacho.drawio*

### 7.18. W18 – Detalle de despacho en tránsito

**Perfil:** Todos · **Ruta:** \#/despachos/DES-… · **Historias:** HU05, HU06 · **Requerimientos:** RF27–RF29.

Aviso de carga en camino, datos del viaje, ítems y equipos; acciones «Guía de despacho», «Anular» y «Confirmar recepción».

![Figura 19. W18 – Detalle de despacho en tránsito](img/D05/figura-19-w18-detalle-de-despacho-en-transito.png)

Figura 19. W18 – Detalle de despacho en tránsito

*Fuente: D05-W18-despacho-en-transito.drawio*

### 7.19. W19 – Recepción en la unidad minera

**Perfil:** Unidad minera · **Ruta:** \#/recepcion · **Historias:** HU06 · **Requerimientos:** RF29.

Despachos en camino con su contenido en etiquetas, «Ver guía» y «Confirmar recepción», más los recibidos recientemente.

![Figura 20. W19 – Recepción en la unidad minera](img/D05/figura-20-w19-recepcion-en-la-unidad-minera.png)

Figura 20. W19 – Recepción en la unidad minera

*Fuente: D05-W19-recepcion-en-la-unidad-minera.drawio*

### 7.20. W20 – Modal «Confirmar la recepción»

**Perfil:** Unidad minera · **Ruta:** \#/recepcion (modal) · **Historias:** HU06 · **Requerimientos:** RF29–RF31.

Atajo «Todo llegó conforme» que llena el formulario, tabla con cantidad recibida, estado y comentario por ítem, llegada de equipos y ayuda de la regla RN24.

![Figura 21. W20 – Modal «Confirmar la recepción»](img/D05/figura-21-w20-modal-confirmar-la-recepcion.png)

Figura 21. W20 – Modal «Confirmar la recepción»

*Fuente: D05-W20-modal-confirmar-la-recepcion.drawio*

### 7.21. W21 – Vehículos

**Perfil:** Oficina · **Ruta:** \#/vehiculos · **Historias:** HU05 · **Requerimientos:** RF54.

Placa, tipo, clase, titularidad, conductor, teléfono, viajes y estado, con historial por placa y aclaración de clase menor y mayor.

![Figura 22. W21 – Vehículos](img/D05/figura-22-w21-vehiculos.png)

Figura 22. W21 – Vehículos

*Fuente: D05-W21-vehiculos.drawio*

### 7.22. W22 – Mantenimiento

**Perfil:** Todos · **Ruta:** \#/mantenimiento · **Historias:** HU07 · **Requerimientos:** RF32, RF36–RF39.

Conteo de órdenes en las seis etapas, filtro de abiertas y cerradas, y tabla con orden, equipo, falla, si detiene la operación, tiempo fuera de operación y estado.

![Figura 23. W22 – Mantenimiento](img/D05/figura-23-w22-mantenimiento.png)

Figura 23. W22 – Mantenimiento

*Fuente: D05-W22-mantenimiento.drawio*

### 7.23. W23 – Reportar falla

**Perfil:** Unidad minera · **Ruta:** \#/mantenimiento/reportar · **Historias:** HU07 · **Requerimientos:** RF32, RF33.

Equipo (con registro de uno nuevo), fecha y hora, descripción, causa probable, si detiene la operación y fotografía.

![Figura 24. W23 – Reportar falla](img/D05/figura-24-w23-reportar-falla.png)

Figura 24. W23 – Reportar falla

*Fuente: D05-W23-reportar-falla.drawio*

### 7.24. W24 – Orden de mantenimiento

**Perfil:** Oficina · **Ruta:** \#/mantenimiento/MAN-… · **Historias:** HU07 · **Requerimientos:** RF34–RF40.

Datos de la orden, tiempo en cada etapa (indicador I7), historial, órdenes anteriores del equipo y acciones «Dar de baja» y «Recoger del taller».

![Figura 25. W24 – Orden de mantenimiento](img/D05/figura-25-w24-orden-de-mantenimiento.png)

Figura 25. W24 – Orden de mantenimiento

*Fuente: D05-W24-orden-de-mantenimiento.drawio*

### 7.25. W25 – Notificaciones

**Perfil:** Todos · **Ruta:** \#/notificaciones · **Historias:** HU08 · **Requerimientos:** RF41–RF43.

Invitación a activar las notificaciones del teléfono, lista con marcas «Nueva» y «Marcar todas como leídas».

![Figura 26. W25 – Notificaciones](img/D05/figura-26-w25-notificaciones.png)

Figura 26. W25 – Notificaciones

*Fuente: D05-W25-notificaciones.drawio*

### 7.26. W26 – Búsqueda

**Perfil:** Todos · **Ruta:** \#/buscar?q= · **Historias:** HU09 · **Requerimientos:** RF46.

Resultados agrupados en pedidos, despachos, mantenimiento y vehículos, con estado vacío por grupo.

![Figura 27. W26 – Búsqueda](img/D05/figura-27-w26-busqueda.png)

Figura 27. W26 – Búsqueda

*Fuente: D05-W26-busqueda.drawio*

### 7.27. W27 – Reportes e indicadores

**Perfil:** Administrador · **Ruta:** \#/reportes · **Historias:** HU10 · **Requerimientos:** RF51–RF53.

Periodo (7 días, 30 días, todo), exportación a Excel, indicadores I1–I7, pedidos por estado, I7 por etapa y pedidos por tipo.

![Figura 28. W27 – Reportes e indicadores](img/D05/figura-28-w27-reportes-e-indicadores.png)

Figura 28. W27 – Reportes e indicadores

*Fuente: D05-W27-reportes-e-indicadores.drawio*

### 7.28. W28 – Auditoría

**Perfil:** Administrador · **Ruta:** \#/auditoria · **Historias:** HU09 · **Requerimientos:** RF47.

Registro inalterable con filtros por texto, usuario y entidad, y paginación.

![Figura 29. W28 – Auditoría](img/D05/figura-29-w28-auditoria.png)

Figura 29. W28 – Auditoría

*Fuente: D05-W28-auditoria.drawio*

### 7.29. W29 – Usuarios

**Perfil:** Administrador · **Ruta:** \#/usuarios · **Historias:** HU01 · **Requerimientos:** RF02–RF04.

Cuentas por perfil con estado y último acceso, y botones «Editar», «Restablecer contraseña» y «Desactivar» en cada fila.

![Figura 30. W29 – Usuarios](img/D05/figura-30-w29-usuarios.png)

Figura 30. W29 – Usuarios

*Fuente: D05-W29-usuarios.drawio*

### 7.30. W30 – Catálogos

**Perfil:** Administrador · **Ruta:** \#/catalogos · **Historias:** HU01 · **Requerimientos:** RF48, RF49.

Ocho catálogos en pestañas laterales; alta de valores y estado activo o inactivo.

![Figura 31. W30 – Catálogos](img/D05/figura-31-w30-catalogos.png)

Figura 31. W30 – Catálogos

*Fuente: D05-W30-catalogos.drawio*

### 7.31. W31 – Parámetros

**Perfil:** Administrador · **Ruta:** \#/parametros · **Historias:** HU01, HU08 · **Requerimientos:** RF43, RF50.

Plazos de alerta para pedidos urgentes y regulares sin leer, con aviso de valores pendientes de confirmación.

![Figura 32. W31 – Parámetros](img/D05/figura-32-w31-parametros.png)

Figura 32. W31 – Parámetros

*Fuente: D05-W31-parametros.drawio*

### 7.32. W32 – Móvil · Inicio de la unidad minera

**Perfil:** Unidad minera · **Ruta:** \#/inicio (≤760 px) · **Historias:** HU02, HU03, HU06 · **Requerimientos:** RF05, RF14, RF29.

Versión de teléfono (390 px) con indicadores en dos columnas, consulta de la oficina, carga en camino y barra inferior con botón central «Nuevo pedido».

![Figura 33. W32 – Móvil · Inicio de la unidad minera](img/D05/figura-33-w32-movil-inicio-de-la-unidad-minera.png)

Figura 33. W32 – Móvil · Inicio de la unidad minera

*Fuente: D05-W32-movil-inicio-p-mina.drawio*

### 7.33. W33 – Móvil · Nuevo pedido sin conexión

**Perfil:** Unidad minera · **Ruta:** \#/nuevo (≤760 px) · **Historias:** HU02 · **Requerimientos:** RF05–RF10.

Formulario en una columna con aviso de sin conexión y botón «Guardar sin conexión»: el pedido queda como borrador y se envía al volver la señal.

![Figura 34. W33 – Móvil · Nuevo pedido sin conexión](img/D05/figura-34-w33-movil-nuevo-pedido-sin-conexion.png)

Figura 34. W33 – Móvil · Nuevo pedido sin conexión

*Fuente: D05-W33-movil-nuevo-pedido-sin-conexion.drawio*

## 8. EVALUACIÓN HEURÍSTICA DE UX/UI

### 8.1. Método

El evaluador revisó el prototipo de alta fidelidad por perfil y por tarea (registrar un pedido sin conexión, decidir la atención, despachar, confirmar la recepción, reportar una falla y consultar indicadores). Cada problema se asoció a una heurística de Nielsen o a un criterio WCAG 2.1 y se calificó con la escala de severidad de Nielsen:

| **Severidad** | **Significado**                 | **Acción**                              |
|---------------|---------------------------------|-----------------------------------------|
| 0             | No es un problema de usabilidad | Ninguna                                 |
| 1             | Cosmético                       | Corregir si hay tiempo                  |
| 2             | Menor                           | Prioridad baja                          |
| 3             | Mayor                           | Corregir antes de construir la pantalla |
| 4             | Catastrófico                    | Corregir antes de liberar               |

### 8.2. Cumplimiento por heurística

| **Heurística de Nielsen**                  | **Resultado** | **Observación**                                                                                    |
|--------------------------------------------|---------------|----------------------------------------------------------------------------------------------------|
| H1 Visibilidad del estado del sistema      | Cumple        | Estados por ítem y pedido, lectura confirmada, barra sin conexión y aviso «Conexión restablecida». |
| H2 Relación con el mundo real              | Cumple        | Vocabulario del negocio (unidad minera, guía, frente, víveres).                                    |
| H3 Control y libertad                      | Cumple        | «Revertir la decisión», «Reevaluar» no enviados, descartar borradores, cancelar en modales.        |
| H4 Consistencia y estándares               | Parcial       | Atajo «⌘K» y formatos de fecha distintos (H07, H13).                                               |
| H5 Prevención de errores                   | Cumple        | Campos obligatorios mínimos, motivo obligatorio para anular y no enviar, cantidades con máximo.    |
| H6 Reconocer antes que recordar            | Parcial       | Secciones dentro de «Más» y acciones en «⋯» (H09, H11).                                            |
| H7 Flexibilidad y eficiencia               | Parcial       | Atajos y búsqueda global, pero objetivos táctiles pequeños (H04).                                  |
| H8 Diseño estético y minimalista           | Parcial       | Modal de decisión denso y textos pequeños en móvil (H05, H10).                                     |
| H9 Ayuda para reconocer y corregir errores | Cumple        | Áreas de error con role=alert, intentos restantes de inicio de sesión.                             |
| H10 Ayuda y documentación                  | Parcial       | Ayudas en formularios; falta una ayuda por perfil (H14).                                           |

### 8.3. Hallazgos

| **N.º** | **Pantalla**                          | **Heurística o criterio**              | **Sev** | **Evidencia**                                                                                                                                                                                                                                        | **Recomendación**                                                                                                                                                     |
|---------|---------------------------------------|----------------------------------------|---------|------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|-----------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| H01     | Todas (móvil y escritorio)            | WCAG 1.4.3 · Contraste mínimo          | 3       | El texto terciario --label-3 (#8B867D) tiene 3,62:1 sobre blanco, 3,20:1 sobre el fondo \#F2F1EE y 3,01:1 sobre los rellenos. Se usa en 22 reglas: etiquetas de la barra inferior (11 px), textos «faint», etiquetas de tablas en móvil y chevrones. | Cambiar --label-3 a \#6B665E (5,04:1 sobre el fondo y 4,74:1 sobre los rellenos) y no bajar de 12 px en ese tono.                                                     |
| H02     | Formularios (W05, W14, W16, W20, W23) | WCAG 1.4.11 · Contraste de componentes | 3       | El borde de campos --stroke (#CFC9BE) tiene 1,65:1 sobre blanco; el límite del campo casi no se distingue a pleno sol en la unidad minera.                                                                                                           | Usar \#8F887C para el borde de campos y casillas (3,51:1 sobre blanco y 3,11:1 sobre el fondo).                                                                       |
| H03     | Todas                                 | WCAG 2.4.7 y 1.4.11 · Foco visible     | 2       | El foco es un contorno dorado \#E4A844 de 2 px con 2,10:1 sobre blanco; hay una sola regla :focus-visible.                                                                                                                                           | Foco doble: contorno de 2 px en \#8A5A12 (5,91:1) con separación de 2 px, y verificar el foco dentro de modales y de la barra inferior.                               |
| H04     | Móvil (W19, W20, W32, W33) y tablas   | Objetivos táctiles · H7 Flexibilidad   | 3       | Botón normal 38 px, pequeño 30 px, botón de icono 36 y 28 px, campos de la tabla de recepción 34 px; la consulta ≤760 px no los agranda. El personal usa el teléfono con guantes y en movimiento.                                                    | En ≤760 px: mínimo 44 px de alto en botones, campos e iconos; 48 px para acciones principales; 8 px de separación entre objetivos.                                    |
| H05     | Móvil (W32, W33)                      | Legibilidad · H8 Diseño minimalista    | 2       | Textos de 10 a 12 px en la barra inferior (11 px), insignias (10 px) y textos auxiliares (12 px).                                                                                                                                                    | Subir a 12 px como mínimo en la barra inferior y a 13 px en textos de apoyo; los campos ya usan 15 px y deben mantenerse.                                             |
| H06     | Etiquetas de estado (pills)           | WCAG 1.4.3 · Contraste mínimo          | 2       | Texto verde \#2E7D32 sobre su tinte: 4,44:1 en tarjetas y 3,94:1 sobre el fondo; naranja \#A15C00: 4,13:1 sobre el fondo. El texto es de 12,5 px.                                                                                                    | Texto verde \#276A2B (5,07:1) y naranja \#8A4F00 (5,22:1); mantener el texto del estado junto al color.                                                               |
| H07     | Barra superior (todas en escritorio)  | H4 Consistencia y estándares           | 1       | El buscador muestra el atajo «⌘K», símbolo de Mac; los usuarios trabajan con Windows y Android.                                                                                                                                                      | Mostrar «Ctrl K» en Windows, ocultarlo en móvil y conservar el atajo.                                                                                                 |
| H08     | W01, menú lateral                     | Seguridad · H8 Minimalismo             | 2       | Chips de usuarios de demostración, «Restablecer datos» y «Mapa del prototipo» son propios del prototipo.                                                                                                                                             | Retirarlos de la versión de producción; si quedaran, sería un problema de seguridad de severidad 4.                                                                   |
| H09     | Móvil · pestaña «Más»                 | H6 Reconocer antes que recordar        | 2       | Despachos, Mantenimiento, Borradores y Notificaciones quedan dentro de «Más».                                                                                                                                                                        | Insignia en «Más» cuando haya borradores o avisos sin leer, y acceso directo a Borradores desde el aviso de Inicio (ya existe).                                       |
| H10     | W10                                   | H8 Minimalismo · carga cognitiva       | 2       | Siete decisiones con explicación, responsables y campos condicionales en un solo modal.                                                                                                                                                              | Agrupar en «Atender» (Comprar, Stock, Parcial, Reemplazo) y «No atender ahora» (Postergar, Consultar, No enviar); preseleccionar la decisión más usada por categoría. |
| H11     | W08, W09 (menú «⋯» del ítem)          | H6 Reconocer antes que recordar        | 1       | Las acciones secundarias de cada ítem están dentro del menú «⋯» (con etiqueta accesible «Acciones del ítem»); en el teléfono no se ve qué contiene.                                                                                                  | Mostrar en el menú la acción más usada como botón visible y conservar el resto en «⋯».                                                                                |
| H12     | W07, W11, W12                         | WCAG 1.4.1 · Uso del color             | 1       | La urgencia se refuerza con una barra lateral de color; cuando la fila no muestra la etiqueta «Urgente», la información depende solo del color.                                                                                                      | Acompañar siempre la barra con la etiqueta «Urgente».                                                                                                                 |
| H13     | Todas                                 | H4 Consistencia (fechas)               | 1       | Conviven «hoy», «mar 15/12», «15/12 07:12» y «martes, 15 de diciembre».                                                                                                                                                                              | Formato único: «15/12 07:12» en tablas, relativo («hace 25 min») solo en avisos, y fecha larga solo en el saludo.                                                     |
| H14     | Todas                                 | H10 Ayuda y documentación              | 1       | Solo hay textos de ayuda en formularios y el «Mapa del prototipo».                                                                                                                                                                                   | Agregar una página corta de ayuda por perfil y enlaces «¿Qué significa?» junto a los estados.                                                                         |

### 8.4. Contraste de color (WCAG 2.1 AA)

Relaciones calculadas con la fórmula de luminancia relativa de WCAG a partir de los colores del código. Texto normal requiere 4,5:1; texto grande y componentes, 3:1.

| **Combinación**                                 | **Relación**    | **Requerido** | **Resultado** |
|-------------------------------------------------|-----------------|---------------|---------------|
| Texto principal \#1C1A17 sobre fondo            | 15,37:1         | 4,5:1         | Cumple        |
| Texto secundario \#5E5A53 sobre fondo           | 6,07:1          | 4,5:1         | Cumple        |
| Texto terciario \#8B867D sobre blanco           | 3,62:1          | 4,5:1         | No cumple     |
| Texto terciario \#8B867D sobre fondo            | 3,20:1          | 4,5:1         | No cumple     |
| Enlace \#8A5A12 sobre blanco                    | 5,91:1          | 4,5:1         | Cumple        |
| Texto oscuro sobre botón dorado                 | 8,25:1          | 4,5:1         | Cumple        |
| Texto blanco sobre dorado (no usar)             | 2,10:1          | 4,5:1         | No cumple     |
| Foco dorado \#E4A844 sobre blanco               | 2,10:1          | 3:1           | No cumple     |
| Borde de campo \#CFC9BE sobre blanco            | 1,65:1          | 3:1           | No cumple     |
| Etiqueta verde sobre su tinte (tarjeta / fondo) | 4,44:1 / 3,94:1 | 4,5:1         | No cumple     |
| Etiqueta naranja sobre su tinte (fondo)         | 4,13:1          | 4,5:1         | No cumple     |
| Etiquetas roja y azul sobre su tinte            | 5,53:1 y 5,56:1 | 4,5:1         | Cumple        |
| Texto rojo de error \#B3261E sobre blanco       | 6,54:1          | 4,5:1         | Cumple        |

### 8.5. Objetivos táctiles

Para el uso en la unidad minera (guantes, exteriores, teléfono con una mano) se toma como referencia 44 × 44 px (WCAG 2.5.5 y guías de Apple; Material recomienda 48 px).

| **Control**                     | **Tamaño actual**                  | **Recomendado en ≤760 px**     |
|---------------------------------|------------------------------------|--------------------------------|
| Botón normal                    | 38 px                              | 44 px                          |
| Botón pequeño                   | 30 px                              | 44 px (o separación de 8 px)   |
| Botón grande                    | 46 px                              | 48 px para la acción principal |
| Botón de icono / pequeño        | 36 px / 28 px                      | 44 px                          |
| Campo de texto                  | 40 px                              | 44 px                          |
| Campos de la tabla de recepción | 34 px                              | 44 px                          |
| Pestañas de la barra inferior   | ≈ 48 px de alto con 11 px de texto | 56 px con 12 px de texto       |

### 8.6. Aciertos que se deben conservar

- Modo sin conexión: barra visible, borradores con fecha del teléfono, «Enviar ahora» desactivado y envío automático con aviso al volver la conexión.
- Confirmación de lectura visible para la unidad minera y lecturas registradas en la oficina.
- Estados con nombre en texto y color, iguales a los del D03 (sección 8).
- Motivo obligatorio para anular, no enviar y postergar; sin cuadros de confirmación genéricos.
- Atajo «Todo llegó conforme» que llena la recepción sin confirmarla por el usuario.
- Migas de pan, estados vacíos con mensaje, búsqueda global y paginación.
- Foco visible, respeto a «movimiento reducido», áreas de error con role=alert.

## 9. TRAZABILIDAD

Relación entre las historias de usuario del D04, los requerimientos funcionales del D03 y los prototipos de este documento.

| **Historia**                         | **Requerimientos**   | **Prototipos**                    |
|--------------------------------------|----------------------|-----------------------------------|
| HU01 Acceso, usuarios y catálogos    | RF01–RF04, RF48–RF50 | W01, W29, W30, W31                |
| HU02 Registrar pedidos               | RF05–RF13            | W02, W05, W06, W07, W08, W32, W33 |
| HU03 Recibir y leer pedidos          | RF14, RF15           | W03, W09, W11                     |
| HU04 Decidir la atención por ítem    | RF16–RF23            | W09, W10, W11, W12, W13, W14      |
| HU05 Despachar                       | RF24–RF28, RF54      | W15, W16, W17, W18, W21           |
| HU06 Recepción y faltantes           | RF29–RF31            | W18, W19, W20                     |
| HU07 Mantenimiento de equipos        | RF32–RF40            | W22, W23, W24                     |
| HU08 Notificaciones y alertas        | RF41–RF43            | W03, W11, W25, W31                |
| HU09 Historial, búsqueda y auditoría | RF44–RF47            | W07, W26, W28                     |
| HU10 Reportes e indicadores          | RF51–RF53            | W04, W27                          |

*Las historias técnicas HT01–HT03 (infraestructura, sincronización sin conexión y seguridad) no tienen pantalla propia; se reflejan en W06, W33 y en los estados sin conexión de W02 y W32.*

## 10. CAMBIOS RECOMENDADOS ANTES DE CODIFICAR

Ordenados por severidad. Los de severidad 3 se incorporan a la definición de terminado de las historias de interfaz desde el Sprint 1.

| **Prioridad** | **Cambio**                                                                                                            | **Hallazgos**      | **Historias**    |
|---------------|-----------------------------------------------------------------------------------------------------------------------|--------------------|------------------|
| 1             | Variables de color accesibles: --label-3 \#6B665E, borde de campo \#8F887C, etiqueta verde \#276A2B, naranja \#8A4F00 | H01, H02, H06      | Todas            |
| 2             | Tamaños mínimos de 44 px en ≤760 px para botones, iconos, campos y la tabla de recepción                              | H04                | HU02, HU06, HU07 |
| 3             | Foco doble visible (#8A5A12) y revisión de foco en modales                                                            | H03                | Todas            |
| 4             | Retirar usuarios de demostración, «Restablecer datos» y «Mapa del prototipo» en producción                            | H08                | HU01             |
| 5             | Texto mínimo de 12 px en la barra inferior y 13 px en apoyos de móvil                                                 | H05                | HU02, HU06       |
| 6             | Agrupar las decisiones del modal en «Atender» y «No atender ahora»                                                    | H10                | HU04             |
| 7             | Insignia en «Más» y etiqueta «Urgente» junto a toda marca de color                                                    | H09, H12           | HU02, HU03       |
| 8             | Formato de fecha único, «Ctrl K», acción visible fuera de «⋯» y ayuda por perfil                                      | H07, H11, H13, H14 | Varias           |

## 11. CONCLUSIONES

- Se elaboraron 33 prototipos de media fidelidad con fuente editable en draw.io y su exportación PNG, más el flujo de navegación por perfil.
- El prototipo de alta fidelidad cumple o cumple parcialmente las 10 heurísticas de Nielsen; no se hallaron problemas catastróficos.
- Los problemas mayores son de contraste (texto terciario y bordes de campo) y de tamaño de los objetivos táctiles en el teléfono, ambos importantes para el uso en la unidad minera.
- Los cambios recomendados son ajustes de variables de diseño y tamaños; no alteran el alcance ni las historias aprobadas en el D04.
- Los prototipos sirven como referencia de maquetación para Angular en los sprints S1 a S5.

## 12. APROBACIÓN

En señal de conformidad con los prototipos y la evaluación descritos, firman:

- Firma: **Rubén Omonte Veramendi**, Gerente General – CONSMIN E.I.R.L.
- Firma: **Adler Clin Omonte Sánchez**, Responsable del proyecto

Huánuco, 16 de diciembre de 2026.
