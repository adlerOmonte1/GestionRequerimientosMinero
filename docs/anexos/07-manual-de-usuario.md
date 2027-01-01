# Anexo 07 · Manual de usuario

**Sistema de pedidos y despachos entre la unidad minera y la oficina · CONSMIN**

Las imágenes son del sistema en funcionamiento el 30/12/2026, con **nombres y datos ficticios**.

## 1. Para empezar

### 1.1. Quién usa el sistema

| Perfil | Para qué entra | Dónde suele usarlo |
|---|---|---|
| **Unidad minera** | Pedir lo que falta, recibir los despachos y reportar fallas de equipos | Teléfono |
| **Oficina** | Leer los pedidos, decidir qué se hace con cada ítem, despachar y seguir los equipos | Computadora |
| **Administrador** | Crear usuarios, mantener las listas y consultar auditoría y reportes | Computadora |

Cada persona ve solo las opciones de su perfil.

### 1.2. Iniciar sesión

![Pantalla de acceso](capturas/acceso-movil.png)

1. Abra la dirección del sistema en Chrome o Safari.
2. Escriba su **Usuario** y su **Contraseña** y toque **Iniciar sesión**.
3. La primera vez se le pide **cambiar la contraseña temporal**: escriba la actual, la nueva y repítala.

- Después de **cinco intentos fallidos** la cuenta se bloquea 30 minutos.
- La sesión vence después de un periodo sin actividad (8 horas).
- Si olvidó la contraseña, pida al Administrador que la restablezca.
- Para cambiarla o salir: menú de usuario → **Cambiar contraseña** o **Cerrar sesión**.

### 1.3. Recibir avisos en el teléfono

En **iPhone**: abra el sistema en Safari, toque **Compartir** → **Agregar a inicio**, abra la aplicación desde su ícono y active las notificaciones. En Android y computadora, toque **Activar** en el aviso que aparece.

![Guía para iPhone](capturas/iphone-inicio-unidad-minera.png)

Aunque no active los avisos, todos quedan en la **campana** (arriba a la derecha).

### 1.4. Buscar

La lupa (o la caja «Buscar código, ítem o placa») encuentra pedidos, despachos, órdenes de mantenimiento y vehículos.

## 2. Unidad minera

### 2.1. Inicio

![Inicio de la unidad minera](capturas/mina-inicio-movil.png)

Muestra los pedidos en curso, las preguntas de la oficina y los pedidos recientes. La barra inferior lleva a **Inicio**, **Pedidos**, **Nuevo pedido** y **Recepción**.

### 2.2. Registrar un pedido

![Nuevo pedido](capturas/mina-nuevo-pedido-movil.png)

1. Toque **Nuevo pedido**.
2. Elija el tipo: **Regular**, **Semanal de víveres** o **Urgente** (en urgente se indica el motivo).
3. Revise la **fecha en que se necesita** y, si quiere, el frente o área y una observación.
4. En cada ítem escriba **Descripción**, **Cantidad** y **Unidad**. Lo demás (categoría, foto, marca, medida, para qué se usa) es opcional.
5. **Agregar ítem** para añadir otro y toque **Enviar pedido**.

El sistema le da un código, por ejemplo `PED-2026-00001`.

### 2.3. Pedir sin señal

![Borradores guardados en el teléfono](capturas/mina-borrador-guardado-movil.png)

1. Llene el pedido como siempre y toque **Guardar sin conexión** o **Guardar borrador**.
2. El pedido queda en **Borradores en este teléfono**, marcado «Se enviará solo».
3. Al volver la señal se envía **una sola vez**. No lo registre de nuevo.

Desde los borradores puede **Editar**, **Descartar** o **Enviar ahora**. Los borradores viven en ese teléfono: no borre los datos del navegador mientras haya pendientes.

### 2.4. Seguir un pedido

![Detalle de un pedido](capturas/mina-detalle-pedido-movil.png)

En **Pedidos** toque el código. Verá quién lo leyó y a qué hora, el estado del pedido y el de cada ítem. Toque un ítem para ver su historial.

| Estado del ítem | Qué significa |
|---|---|
| Registrado | La oficina aún no decide |
| En consulta | La oficina le hizo una pregunta |
| Por comprar | Se va a comprar |
| En almacén | Listo para despachar |
| Postergado | Se verá en la fecha indicada |
| No enviado | No se enviará; se muestra el motivo |
| Despachado | Va en camino |
| Recibido / Recibido con observación | Llegó, conforme o con algún problema |
| Faltante | No llegó o llegó incompleto; la oficina lo decide de nuevo |
| Anulado | Se anuló, con motivo |

**Cambiar un pedido**

- **Editar** un ítem: solo antes de que la oficina lea el pedido.
- **Agregar ítem:** mientras el pedido no esté cerrado ni anulado.
- **Anular un ítem:** indique el motivo; no se puede si ya fue despachado.
- **Anular pedido:** solo si ningún ítem fue despachado.

### 2.5. Responder una consulta

![Consulta de la oficina](capturas/mina-responder-consulta-movil.png)

En el inicio, bajo **La oficina pregunta**, toque **Responder**, escriba su respuesta y envíela. El ítem vuelve a la bandeja de la oficina.

### 2.6. Recibir un despacho

![Recepción](capturas/mina-recepcion-movil.png)

1. Toque **Recepción** y elija el despacho en camino.
2. Toque **Confirmar recepción**.
3. Si llegó todo, marque **Todo llegó conforme**. Si no, escriba la **cantidad recibida** y el **estado** de cada ítem; en lo dañado o diferente, escriba qué pasó.
4. Marque los equipos que llegaron y confirme.

Lo que no llegó queda como **Faltante** y la oficina lo ve en su bandeja.

![Confirmar recepción](capturas/mina-confirmar-recepcion-movil.png)

### 2.7. Reportar la falla de un equipo

![Reportar falla](capturas/mina-reportar-falla-movil.png)

1. **Mantenimiento** → **Reportar falla**.
2. Elija el **equipo**; si no está, use «Registrar un equipo nuevo».
3. Indique la fecha, la descripción, si detiene la operación y, si puede, una foto.
4. Toque **Reportar falla**.

## 3. Oficina

### 3.1. Inicio y bandeja

![Inicio de la oficina](capturas/oficina-inicio-escritorio.png)

![Bandeja de pendientes](capturas/oficina-bandeja-escritorio.png)

La **Bandeja de pendientes** reúne los pedidos sin leer, los ítems sin decisión, las consultas respondidas, las que esperan respuesta, los postergados cuya fecha llegó y los faltantes. Lo urgente va primero.

### 3.2. Leer un pedido y decidir

Al abrir un pedido queda registrada su lectura. Toque **Decidir la atención** en cada ítem:

![Las siete decisiones](capturas/oficina-decidir-atencion-escritorio.png)

| Decisión | Qué hace | Qué se pide |
|---|---|---|
| Comprar | El ítem pasa a «Por comprar» | Responsables |
| Stock de almacén | Pasa a «En almacén» | Responsables |
| Parcial | Atiende una parte; el saldo queda en otra línea | Cantidad de cada parte |
| Reemplazo | Se envía un artículo sustituto | El sustituto |
| Postergar | Reaparece en la fecha prevista | Motivo y fecha futura |
| Consultar | Pregunta a la unidad minera | La pregunta |
| No enviar | Va a la bandeja de no enviados | Motivo |

Mientras no se despache, una decisión se puede **revertir** con un comentario.

![Pedido en atención](capturas/oficina-detalle-atencion-escritorio.png)

### 3.3. Mis encargos y no enviados

![Mis encargos](capturas/oficina-mis-encargos-escritorio.png)

En **Mis encargos** toque **Comprado** (puede anotar el proveedor): el ítem queda listo para despachar.

![No enviados](capturas/oficina-no-enviados-escritorio.png)

En **No enviados** puede **Reevaluar** un ítem escribiendo un comentario.

### 3.4. Pedido por llamada o mensaje

![Pedido por llamada](capturas/oficina-pedido-por-llamada-escritorio.png)

**Pedido por llamada** → elija el **solicitante** y el **canal de origen**, llene los ítems y toque **Registrar pedido**. Queda como leído por usted.

### 3.5. Despachar

![Nuevo despacho](capturas/oficina-nuevo-despacho-escritorio.png)

1. Toque **Despacho** (o **Nuevo despacho**).
2. Elija el **sentido**, el **vehículo**, el **conductor** y la hora de **salida**.
3. Marque los ítems en almacén (puede enviar una parte) y los equipos que viajan.
4. Anote bultos y observación. Si viaja sin carga, escriba el motivo.
5. Toque **Registrar y generar guía**. El despacho recibe un código, por ejemplo `DES-2026-00001`.

![Detalle de un despacho](capturas/oficina-detalle-despacho-escritorio.png)

Desde el despacho puede abrir la **Guía de despacho**, **Ajustar salida** o **Anular** (antes de cualquier recepción, con motivo).

### 3.6. Imprimir la guía

![Guía de despacho](capturas/oficina-guia-despacho-escritorio.png)

Toque **Guía de despacho** → **Descargar para imprimir**, e imprima en A4. Firman quien entrega, el conductor y quien recibe.

### 3.7. Vehículos

![Vehículos](capturas/oficina-vehiculos-escritorio.png)

**Registrar vehículo**: placa, tipo, propio o alquilado y conductor habitual. **Ver** muestra los viajes de cada placa.

### 3.8. Mantenimiento de equipos

![Mantenimiento](capturas/oficina-mantenimiento-escritorio.png)

![Detalle de una orden](capturas/oficina-detalle-orden-escritorio.png)

Cada falla es una orden (`MAN-2026-00001`) con el tiempo en cada etapa:

Reportado → En traslado a la oficina → En la oficina → En el taller → En almacén → En traslado a la unidad minera → En operación.

- Los **traslados** se registran con un despacho y se confirman en la recepción.
- En la orden se registra la entrega al taller, el recojo, o que no requiere taller.
- **Dar de baja** un equipo exige un motivo.
- La unidad minera puede cerrar una falla resuelta en el lugar, con un comentario.

## 4. Administrador

### 4.1. Inicio

![Inicio del Administrador](capturas/admin-inicio-escritorio.png)

El Administrador consulta y configura; no registra pedidos ni decisiones de atención.

### 4.2. Usuarios

![Usuarios](capturas/admin-usuarios-escritorio.png)

![Nuevo usuario](capturas/admin-nuevo-usuario-escritorio.png)

1. **Usuarios** → **Nuevo usuario**: nombres, apellidos, nombre de usuario, perfil y cargo.
2. El sistema muestra una **contraseña temporal una sola vez**: entréguesela a la persona.
3. Desde el menú de cada fila puede editar, **desactivar**, activar o **restablecer la contraseña**.

No se eliminan usuarios. El único Administrador activo no se puede desactivar.

### 4.3. Catálogos y parámetros

![Catálogos](capturas/admin-catalogos-escritorio.png)

Unidades de medida, categorías, motivos de no envío, frentes o áreas, tipos de equipo y de vehículo y talleres. Un valor **inactivo** deja de ofrecerse, pero se conserva en los registros antiguos.

![Parámetros](capturas/admin-parametros-escritorio.png)

En **Parámetros** se fijan los plazos de alerta: minutos sin leer para un pedido urgente y horas para uno regular.

### 4.4. Auditoría

![Auditoría](capturas/admin-auditoria-escritorio.png)

Cada acción con fecha, hora y usuario. Se filtra por texto, usuario, entidad, acción y fechas. No se puede editar ni borrar.

### 4.5. Reportes e indicadores

![Reportes](capturas/admin-reportes-escritorio.png)

Elija el periodo (7 días, 30 días, todo o fechas). Muestra los tiempos de lectura y de atención, la decisión oportuna, los ítems conformes, los faltantes, la recepción confirmada y el tiempo en mantenimiento. **Exportar a Excel** descarga cada reporte.

## 5. Preguntas frecuentes

| Pregunta | Respuesta |
|---|---|
| No me llegan avisos al iPhone | Agregue la aplicación a la pantalla de inicio y active las notificaciones desde su ícono |
| No puedo editar un ítem | La oficina ya leyó el pedido: agregue un ítem nuevo o anule el anterior |
| El sistema avisa que otra persona cambió el registro | Actualice la pantalla y repita el cambio |
| Guardé sin señal y no veo el pedido | Mire en Borradores; se envía solo al volver la señal |
| La cuenta está bloqueada | Espere 30 minutos o pida ayuda al Administrador |

## Apéndice · Otras pantallas

### Acceso en computadora

![Acceso en computadora](capturas/acceso-escritorio.png)

### Unidad minera: inicio en computadora

![Unidad minera: inicio en computadora](capturas/mina-inicio-escritorio.png)

### Unidad minera: lista de pedidos

![Unidad minera: lista de pedidos](capturas/mina-mis-pedidos-movil.png)

### Unidad minera: pedido con faltante

![Unidad minera: pedido con faltante](capturas/mina-pedido-con-faltante-movil.png)

### Unidad minera: anular un pedido

![Unidad minera: anular un pedido](capturas/mina-anular-pedido-movil.png)

### Unidad minera: registrar sin conexión

![Unidad minera: registrar sin conexión](capturas/mina-nuevo-pedido-sin-conexion-movil.png)

### Unidad minera: borradores ya enviados (lista vacía)

![Unidad minera: borradores ya enviados (lista vacía)](capturas/mina-borrador-enviado-movil.png)

### Unidad minera: mantenimiento

![Unidad minera: mantenimiento](capturas/mina-mantenimiento-movil.png)

### Unidad minera: notificaciones

![Unidad minera: notificaciones](capturas/mina-notificaciones-movil.png)

### Unidad minera: buscar

![Unidad minera: buscar](capturas/mina-buscar-movil.png)

### Oficina: inicio en teléfono

![Oficina: inicio en teléfono](capturas/oficina-inicio-movil.png)

### Oficina: pedidos

![Oficina: pedidos](capturas/oficina-pedidos-escritorio.png)

### Oficina: despachos

![Oficina: despachos](capturas/oficina-despachos-escritorio.png)

### Oficina: registrar vehículo

![Oficina: registrar vehículo](capturas/oficina-registrar-vehiculo-escritorio.png)

### Oficina: notificaciones

![Oficina: notificaciones](capturas/oficina-notificaciones-escritorio.png)

### Oficina: buscar

![Oficina: buscar](capturas/oficina-buscar-escritorio.png)

### Administrador: buscar

![Administrador: buscar](capturas/admin-buscar-escritorio.png)
