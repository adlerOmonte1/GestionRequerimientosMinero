# De los problemas a los requerimientos

> Copia fiel de [D03 11. TRAZ](../expediente/D03-especificacion-requerimientos.md).

## 11. TRAZABILIDAD

### 11.1. De los problemas identificados a los requerimientos

| **Problema (D02)** | **Descripción**                                        | **Requerimientos que lo atienden**                                                                   |
|--------------------|--------------------------------------------------------|------------------------------------------------------------------------------------------------------|
| P1                 | Requerimientos olvidados o que nadie asume             | RF05, RF06, RF09, RF12, RF14, RF16, RF20, RF41, RF42, RF43                                           |
| P2                 | Lectura tardía de los requerimientos                   | RF14, RF15, RF21, RF41, RF42, RF43, RF50                                                             |
| P3                 | Ausencia de un responsable asignado                    | RF15, RF16, RF17, RF41, RF43                                                                         |
| P4                 | Despacho sin trazabilidad (guía manuscrita incompleta) | RF24, RF25, RF26, RF27, RF36, RF54                                                                   |
| P5                 | Recepción y faltantes sin registro formal              | RF29, RF30, RF31                                                                                     |
| P6                 | Dependencia de la conectividad en la unidad minera     | RF08                                                                                                 |
| P7                 | Ausencia de datos e historial                          | RF05, RF06, RF09, RF10, RF13, RF18, RF19, RF20, RF23, RF44, RF45, RF46, RF47, RF51, RF52, RF53, RF54 |
| P8                 | Equipos en mantenimiento sin seguimiento               | RF32, RF33, RF34, RF35, RF36, RF37, RF38, RF39, RF40                                                 |

### 11.2. De los requerimientos a las épicas

| **Épica** | **Módulo**                               | **Requerimientos** | **Cantidad** |
|-----------|------------------------------------------|--------------------|--------------|
| E01       | A. Acceso y usuarios                     | RF01 a RF04        | 4            |
| E02       | B. Registro de pedidos                   | RF05 a RF13        | 9            |
| E03       | C. Atención en la oficina administrativa | RF14 a RF23        | 10           |
| E04       | D. Despacho y traslado                   | RF24 a RF28, RF54  | 6            |
| E05       | E. Recepción y faltantes                 | RF29 a RF31        | 3            |
| E06       | F. Mantenimiento de equipos              | RF32 a RF40        | 9            |
| E07       | G. Notificaciones y alertas              | RF41 a RF43        | 3            |
| E08       | H. Auditoría, historial y consulta       | RF44 a RF47        | 4            |
| E01       | I. Catálogos y parámetros                | RF48 a RF50        | 3            |
| E09       | J. Reportes                              | RF51 a RF53        | 3            |

En total se especifican 54 requerimientos funcionales (42 esenciales, 11 importantes y 1 deseable), 22 requerimientos no funcionales y 26 reglas de negocio. La relación entre requerimientos e historias de usuario se establecerá en el product backlog (D04).
