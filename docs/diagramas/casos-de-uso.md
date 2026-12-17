# Diagrama de casos de uso del sistema

> Generado por `scripts/docs/generar_casos_de_uso.py` desde el título y el actor de cada caso de uso en `docs/modulos/`. Si cambia un caso de uso, se vuelve a generar.

Un solo diagrama para todo el sistema: 50 casos de uso agrupados por módulo dentro del límite del sistema. Los tres perfiles heredan de «Usuario del sistema» (lo que hace el usuario del sistema lo puede hacer cualquier perfil). Cada columna es un módulo.

```mermaid
flowchart TB
    USR(["👤 Usuario del sistema"])
    MINA(["👤 Personal de Unidad Minera"])
    OFI(["👤 Personal de Oficina"])
    ADM(["👤 Administrador"])
    USR -. generaliza .-> MINA
    USR -. generaliza .-> OFI
    USR -. generaliza .-> ADM
    subgraph SIS["Sistema de pedidos y despachos mina–oficina"]
        direction TB
        subgraph M01["M01 · Acceso, usuarios y catálogos"]
            CU01_1(["CU-01.1 Iniciar sesión según el perfil"])
            CU01_2(["CU-01.2 Gestionar usuarios y perfiles"])
            CU01_3(["CU-01.3 Recuperar la contraseña"])
            CU01_4(["CU-01.4 Gestionar los catálogos base"])
            CU01_5(["CU-01.5 Alimentar el catálogo de ítems con el uso"])
            CU01_6(["CU-01.6 Configurar los parámetros de operación"])
        end
        subgraph M02["M02 · Registro de pedidos"]
            CU02_1(["CU-02.1 Registrar un pedido con sus ítems"])
            CU02_2(["CU-02.2 Recibir sugerencias del catálogo al escribir"])
            CU02_3(["CU-02.3 Guardar borradores sin conexión y enviarlos sin duplicados"])
            CU02_4(["CU-02.4 Registrar un pedido a nombre del solicitante"])
            CU02_5(["CU-02.5 Corregir un ítem y agregar ítems"])
            CU02_6(["CU-02.6 Anular un ítem o un pedido antes del despacho"])
            CU02_7(["CU-02.7 Responder las consultas de la oficina"])
            CU02_8(["CU-02.8 Consultar los pedidos y su estado"])
        end
        subgraph M03["M03 · Atención en la oficina"]
            CU03_1(["CU-03.1 Ver la bandeja de pendientes de la oficina"])
            CU03_2(["CU-03.2 Registrar la lectura de un pedido"])
            CU04_1(["CU-04.1 Decidir la atención de cada ítem"])
            CU04_2(["CU-04.2 Asignar y reasignar responsables"])
            CU04_3(["CU-04.3 Marcar un ítem como comprado"])
            CU04_4(["CU-04.4 Atender parcialmente un ítem"])
            CU04_5(["CU-04.5 Marcar un ítem como no enviado y reevaluarlo"])
            CU04_6(["CU-04.6 Postergar un ítem"])
            CU04_7(["CU-04.7 Registrar el monto de lo comprado"])
            CU04_8(["CU-04.8 Conocer el estado calculado del pedido"])
        end
        subgraph M04["M04 · Despacho y traslado"]
            CU05_1(["CU-05.1 Registrar vehículos con su conductor habitual"])
            CU05_2(["CU-05.2 Registrar un despacho"])
            CU05_3(["CU-05.3 Imprimir la guía de despacho"])
            CU05_4(["CU-05.4 Consultar salidas y llegadas por vehículo"])
            CU05_5(["CU-05.5 Anular un despacho"])
        end
        subgraph M05["M05 · Recepción y faltantes"]
            CU06_1(["CU-06.1 Confirmar la recepción ítem por ítem"])
            CU06_2(["CU-06.2 Devolver los faltantes a la oficina"])
            CU06_3(["CU-06.3 Generar la reposición de un ítem recibido con observación"])
        end
        subgraph M06["M06 · Mantenimiento de equipos"]
            CU07_1(["CU-07.1 Reportar la falla de un equipo"])
            CU07_2(["CU-07.2 Seguir los estados de la orden de mantenimiento"])
            CU07_3(["CU-07.3 Registrar quién traslada, entrega o recoge un equipo"])
            CU07_4(["CU-07.4 Incluir equipos en los despachos"])
            CU07_5(["CU-07.5 Registrar talleres"])
            CU07_6(["CU-07.6 Dar de baja un equipo sin reparación"])
            CU07_7(["CU-07.7 Medir los tiempos de mantenimiento"])
            CU07_8(["CU-07.8 Consultar los equipos en mantenimiento"])
        end
        subgraph M07["M07 · Notificaciones y alertas"]
            CU08_1(["CU-08.1 Recibir notificaciones push"])
            CU08_2(["CU-08.2 Consultar la bandeja de notificaciones"])
            CU08_3(["CU-08.3 Alertar por pedidos sin leer o sin tomar"])
        end
        subgraph M08["M08 · Auditoría e historial"]
            CU09_1(["CU-09.1 Auditar cada operación"])
            CU09_2(["CU-09.2 Ver la línea de tiempo de pedidos, ítems y órdenes"])
            CU09_3(["CU-09.3 Buscar y filtrar pedidos, despachos y órdenes"])
            CU09_4(["CU-09.4 Consultar la auditoría"])
        end
        subgraph M09["M09 · Reportes"]
            CU10_1(["CU-10.1 Emitir reportes de gestión"])
            CU10_2(["CU-10.2 Calcular los indicadores de seguimiento"])
            CU10_3(["CU-10.3 Exportar a Excel"])
        end
    end
    CU01_1 ~~~ CU01_2 ~~~ CU01_3 ~~~ CU01_4 ~~~ CU01_5 ~~~ CU01_6
    CU02_1 ~~~ CU02_2 ~~~ CU02_3 ~~~ CU02_4 ~~~ CU02_5 ~~~ CU02_6 ~~~ CU02_7 ~~~ CU02_8
    CU03_1 ~~~ CU03_2 ~~~ CU04_1 ~~~ CU04_2 ~~~ CU04_3 ~~~ CU04_4 ~~~ CU04_5 ~~~ CU04_6 ~~~ CU04_7 ~~~ CU04_8
    CU05_1 ~~~ CU05_2 ~~~ CU05_3 ~~~ CU05_4 ~~~ CU05_5
    CU06_1 ~~~ CU06_2 ~~~ CU06_3
    CU07_1 ~~~ CU07_2 ~~~ CU07_3 ~~~ CU07_4 ~~~ CU07_5 ~~~ CU07_6 ~~~ CU07_7 ~~~ CU07_8
    CU08_1 ~~~ CU08_2 ~~~ CU08_3
    CU09_1 ~~~ CU09_2 ~~~ CU09_3 ~~~ CU09_4
    CU10_1 ~~~ CU10_2 ~~~ CU10_3
    USR --- CU01_1
    ADM --- CU01_2
    USR --- CU01_3
    ADM --- CU01_4
    ADM --- CU01_5
    ADM --- CU01_6
    MINA --- CU02_1
    MINA --- CU02_2
    MINA --- CU02_3
    OFI --- CU02_4
    MINA --- CU02_5
    MINA --- CU02_6
    MINA --- CU02_7
    MINA --- CU02_8
    OFI --- CU03_1
    OFI --- CU03_2
    OFI --- CU04_1
    OFI --- CU04_2
    OFI --- CU04_3
    OFI --- CU04_4
    OFI --- CU04_5
    OFI --- CU04_6
    OFI --- CU04_7
    USR --- CU04_8
    OFI --- CU05_1
    OFI --- CU05_2
    OFI --- CU05_3
    OFI --- CU05_4
    OFI --- CU05_5
    MINA --- CU06_1
    OFI --- CU06_2
    MINA --- CU06_3
    MINA --- CU07_1
    OFI --- CU07_2
    OFI --- CU07_3
    OFI --- CU07_4
    OFI --- CU07_5
    OFI --- CU07_6
    OFI --- CU07_7
    USR --- CU07_8
    USR --- CU08_1
    USR --- CU08_2
    OFI --- CU08_3
    ADM --- CU09_1
    USR --- CU09_2
    USR --- CU09_3
    ADM --- CU09_4
    ADM --- CU10_1
    ADM --- CU10_2
    ADM --- CU10_3
    classDef actor fill:#fff,stroke:#333,stroke-width:2px
    class USR,MINA,OFI,ADM actor
```

## Casos de uso por actor

| Caso de uso | Nombre | Actor | Módulo |
|---|---|---|---|
| [CU-01.1](../modulos/M01-acceso-usuarios-catalogos/casos-de-uso/CU-01.1-iniciar-sesion-segun-el-perfil.md) | Iniciar sesión según el perfil | usuario del sistema | M01 |
| [CU-01.2](../modulos/M01-acceso-usuarios-catalogos/casos-de-uso/CU-01.2-gestionar-usuarios-y-perfiles.md) | Gestionar usuarios y perfiles | Administrador | M01 |
| [CU-01.3](../modulos/M01-acceso-usuarios-catalogos/casos-de-uso/CU-01.3-recuperar-la-contrasena.md) | Recuperar la contraseña | usuario del sistema | M01 |
| [CU-01.4](../modulos/M01-acceso-usuarios-catalogos/casos-de-uso/CU-01.4-gestionar-los-catalogos-base.md) | Gestionar los catálogos base | Administrador | M01 |
| [CU-01.5](../modulos/M01-acceso-usuarios-catalogos/casos-de-uso/CU-01.5-alimentar-el-catalogo-de-items-con-el-uso.md) | Alimentar el catálogo de ítems con el uso | Administrador | M01 |
| [CU-01.6](../modulos/M01-acceso-usuarios-catalogos/casos-de-uso/CU-01.6-configurar-los-parametros-de-operacion.md) | Configurar los parámetros de operación | Administrador | M01 |
| [CU-02.1](../modulos/M02-registro-pedidos/casos-de-uso/CU-02.1-registrar-un-pedido-con-sus-items.md) | Registrar un pedido con sus ítems | Personal de Unidad Minera | M02 |
| [CU-02.2](../modulos/M02-registro-pedidos/casos-de-uso/CU-02.2-recibir-sugerencias-del-catalogo-al-escribir.md) | Recibir sugerencias del catálogo al escribir | Personal de Unidad Minera | M02 |
| [CU-02.3](../modulos/M02-registro-pedidos/casos-de-uso/CU-02.3-guardar-borradores-sin-conexion-y-enviarlos-sin-du.md) | Guardar borradores sin conexión y enviarlos sin duplicados | Personal de Unidad Minera | M02 |
| [CU-02.4](../modulos/M02-registro-pedidos/casos-de-uso/CU-02.4-registrar-un-pedido-a-nombre-del-solicitante.md) | Registrar un pedido a nombre del solicitante | Personal de Oficina | M02 |
| [CU-02.5](../modulos/M02-registro-pedidos/casos-de-uso/CU-02.5-corregir-un-item-y-agregar-items.md) | Corregir un ítem y agregar ítems | Personal de Unidad Minera | M02 |
| [CU-02.6](../modulos/M02-registro-pedidos/casos-de-uso/CU-02.6-anular-un-item-o-un-pedido-antes-del-despacho.md) | Anular un ítem o un pedido antes del despacho | Personal de Unidad Minera | M02 |
| [CU-02.7](../modulos/M02-registro-pedidos/casos-de-uso/CU-02.7-responder-las-consultas-de-la-oficina.md) | Responder las consultas de la oficina | Personal de Unidad Minera | M02 |
| [CU-02.8](../modulos/M02-registro-pedidos/casos-de-uso/CU-02.8-consultar-los-pedidos-y-su-estado.md) | Consultar los pedidos y su estado | Personal de Unidad Minera | M02 |
| [CU-03.1](../modulos/M03-atencion-oficina/casos-de-uso/CU-03.1-ver-la-bandeja-de-pendientes-de-la-oficina.md) | Ver la bandeja de pendientes de la oficina | Personal de Oficina | M03 |
| [CU-03.2](../modulos/M03-atencion-oficina/casos-de-uso/CU-03.2-registrar-la-lectura-de-un-pedido.md) | Registrar la lectura de un pedido | Personal de Oficina | M03 |
| [CU-04.1](../modulos/M03-atencion-oficina/casos-de-uso/CU-04.1-decidir-la-atencion-de-cada-item.md) | Decidir la atención de cada ítem | Personal de Oficina | M03 |
| [CU-04.2](../modulos/M03-atencion-oficina/casos-de-uso/CU-04.2-asignar-y-reasignar-responsables.md) | Asignar y reasignar responsables | Personal de Oficina | M03 |
| [CU-04.3](../modulos/M03-atencion-oficina/casos-de-uso/CU-04.3-marcar-un-item-como-comprado.md) | Marcar un ítem como comprado | Personal de Oficina | M03 |
| [CU-04.4](../modulos/M03-atencion-oficina/casos-de-uso/CU-04.4-atender-parcialmente-un-item.md) | Atender parcialmente un ítem | Personal de Oficina | M03 |
| [CU-04.5](../modulos/M03-atencion-oficina/casos-de-uso/CU-04.5-marcar-un-item-como-no-enviado-y-reevaluarlo.md) | Marcar un ítem como no enviado y reevaluarlo | Personal de Oficina | M03 |
| [CU-04.6](../modulos/M03-atencion-oficina/casos-de-uso/CU-04.6-postergar-un-item.md) | Postergar un ítem | Personal de Oficina | M03 |
| [CU-04.7](../modulos/M03-atencion-oficina/casos-de-uso/CU-04.7-registrar-el-monto-de-lo-comprado.md) | Registrar el monto de lo comprado | Personal de Oficina | M03 |
| [CU-04.8](../modulos/M03-atencion-oficina/casos-de-uso/CU-04.8-conocer-el-estado-calculado-del-pedido.md) | Conocer el estado calculado del pedido | usuario del sistema | M03 |
| [CU-05.1](../modulos/M04-despacho-traslado/casos-de-uso/CU-05.1-registrar-vehiculos-con-su-conductor-habitual.md) | Registrar vehículos con su conductor habitual | Personal de Oficina | M04 |
| [CU-05.2](../modulos/M04-despacho-traslado/casos-de-uso/CU-05.2-registrar-un-despacho.md) | Registrar un despacho | Personal de Oficina | M04 |
| [CU-05.3](../modulos/M04-despacho-traslado/casos-de-uso/CU-05.3-imprimir-la-guia-de-despacho.md) | Imprimir la guía de despacho | Personal de Oficina | M04 |
| [CU-05.4](../modulos/M04-despacho-traslado/casos-de-uso/CU-05.4-consultar-salidas-y-llegadas-por-vehiculo.md) | Consultar salidas y llegadas por vehículo | Personal de Oficina | M04 |
| [CU-05.5](../modulos/M04-despacho-traslado/casos-de-uso/CU-05.5-anular-un-despacho.md) | Anular un despacho | Personal de Oficina | M04 |
| [CU-06.1](../modulos/M05-recepcion-faltantes/casos-de-uso/CU-06.1-confirmar-la-recepcion-item-por-item.md) | Confirmar la recepción ítem por ítem | Personal de Unidad Minera | M05 |
| [CU-06.2](../modulos/M05-recepcion-faltantes/casos-de-uso/CU-06.2-devolver-los-faltantes-a-la-oficina.md) | Devolver los faltantes a la oficina | Personal de Oficina | M05 |
| [CU-06.3](../modulos/M05-recepcion-faltantes/casos-de-uso/CU-06.3-generar-la-reposicion-de-un-item-recibido-con-obse.md) | Generar la reposición de un ítem recibido con observación | Personal de Unidad Minera | M05 |
| [CU-07.1](../modulos/M06-mantenimiento-equipos/casos-de-uso/CU-07.1-reportar-la-falla-de-un-equipo.md) | Reportar la falla de un equipo | Personal de Unidad Minera | M06 |
| [CU-07.2](../modulos/M06-mantenimiento-equipos/casos-de-uso/CU-07.2-seguir-los-estados-de-la-orden-de-mantenimiento.md) | Seguir los estados de la orden de mantenimiento | Personal de Oficina | M06 |
| [CU-07.3](../modulos/M06-mantenimiento-equipos/casos-de-uso/CU-07.3-registrar-quien-traslada-entrega-o-recoge-un-equip.md) | Registrar quién traslada, entrega o recoge un equipo | Personal de Oficina | M06 |
| [CU-07.4](../modulos/M06-mantenimiento-equipos/casos-de-uso/CU-07.4-incluir-equipos-en-los-despachos.md) | Incluir equipos en los despachos | Personal de Oficina | M06 |
| [CU-07.5](../modulos/M06-mantenimiento-equipos/casos-de-uso/CU-07.5-registrar-talleres.md) | Registrar talleres | Personal de Oficina | M06 |
| [CU-07.6](../modulos/M06-mantenimiento-equipos/casos-de-uso/CU-07.6-dar-de-baja-un-equipo-sin-reparacion.md) | Dar de baja un equipo sin reparación | Personal de Oficina | M06 |
| [CU-07.7](../modulos/M06-mantenimiento-equipos/casos-de-uso/CU-07.7-medir-los-tiempos-de-mantenimiento.md) | Medir los tiempos de mantenimiento | Personal de Oficina | M06 |
| [CU-07.8](../modulos/M06-mantenimiento-equipos/casos-de-uso/CU-07.8-consultar-los-equipos-en-mantenimiento.md) | Consultar los equipos en mantenimiento | usuario del sistema | M06 |
| [CU-08.1](../modulos/M07-notificaciones-alertas/casos-de-uso/CU-08.1-recibir-notificaciones-push.md) | Recibir notificaciones push | usuario del sistema | M07 |
| [CU-08.2](../modulos/M07-notificaciones-alertas/casos-de-uso/CU-08.2-consultar-la-bandeja-de-notificaciones.md) | Consultar la bandeja de notificaciones | usuario del sistema | M07 |
| [CU-08.3](../modulos/M07-notificaciones-alertas/casos-de-uso/CU-08.3-alertar-por-pedidos-sin-leer-o-sin-tomar.md) | Alertar por pedidos sin leer o sin tomar | Personal de Oficina | M07 |
| [CU-09.1](../modulos/M08-auditoria-historial/casos-de-uso/CU-09.1-auditar-cada-operacion.md) | Auditar cada operación | Administrador | M08 |
| [CU-09.2](../modulos/M08-auditoria-historial/casos-de-uso/CU-09.2-ver-la-linea-de-tiempo-de-pedidos-items-y-ordenes.md) | Ver la línea de tiempo de pedidos, ítems y órdenes | usuario del sistema | M08 |
| [CU-09.3](../modulos/M08-auditoria-historial/casos-de-uso/CU-09.3-buscar-y-filtrar-pedidos-despachos-y-ordenes.md) | Buscar y filtrar pedidos, despachos y órdenes | usuario del sistema | M08 |
| [CU-09.4](../modulos/M08-auditoria-historial/casos-de-uso/CU-09.4-consultar-la-auditoria.md) | Consultar la auditoría | Administrador | M08 |
| [CU-10.1](../modulos/M09-reportes/casos-de-uso/CU-10.1-emitir-reportes-de-gestion.md) | Emitir reportes de gestión | Administrador | M09 |
| [CU-10.2](../modulos/M09-reportes/casos-de-uso/CU-10.2-calcular-los-indicadores-de-seguimiento.md) | Calcular los indicadores de seguimiento | Administrador | M09 |
| [CU-10.3](../modulos/M09-reportes/casos-de-uso/CU-10.3-exportar-a-excel.md) | Exportar a Excel | Administrador | M09 |
