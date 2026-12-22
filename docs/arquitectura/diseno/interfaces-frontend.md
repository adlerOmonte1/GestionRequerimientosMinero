# Interfaces del frontend

Cómo se construye la interfaz Angular: biblioteca de componentes, variables de diseño, navegación por perfil, componentes compartidos y qué componentes forman cada pantalla W01–W33. Resuelve el pendiente B2.

> **Base, no techo.** Este documento fija el punto de partida para que todas las pantallas se construyan igual. Si al programar aparece una solución mejor (un componente más simple, una refactorización, un requerimiento nuevo, una deuda técnica), se aplica: primero se actualiza este documento o se registra la decisión, y después se cambia el código. Lo que no se hace es improvisar en silencio ni quedarse con una solución peor solo porque está escrita aquí.

Fuentes: D05 §4 a §10 (`docs/expediente/D05-mockups-evaluacion-heuristica.md`), D06 §8, ADR-03, `docs/trazabilidad/pantallas.md`. Lo marcado como **propuesta** no está en el expediente.

## 1. Biblioteca de componentes

| Decisión | Valor | Razón |
|---|---|---|
| Biblioteca | **Angular Material 17.3 + Angular CDK 17.3** | Es la que usa la tesis LogisticaMinera; ambos sistemas se unirán más adelante y compartir la base visual evita rehacer pantallas |
| Tema | Tema propio de Material con las variables de la sección 2 | El D05 §6 define colores y tamaños propios; Material aporta comportamiento y accesibilidad |
| Íconos | Material Symbols (los de Material) | Sin dependencias extra |
| Tablas y paginación | `mat-table` + `mat-paginator` de 20 filas | Paginación de 20 del D06 §7.4 |
| Modales | `MatDialog` | W10, W17, W20 son modales en el D05 |
| Formularios | Formularios reactivos tipados + `mat-form-field` | D06 §8, ADR-03 |

## 2. Variables de diseño

El sistema visual es el del frontend de la tesis LogisticaMinera (ADR-21), en `src/styles/`: colores, fuentes alojadas (Barlow y Material Icons en `src/assets/fuentes/`), escala de letra, espacios, radios, sombras, puntos de corte y piezas comunes (`componentes/`). Su paleta sale del mismo prototipo que el D05 §6. Ningún componente escribe un color, una letra o un radio a mano: usa la variable.

| Variable | Valor | Uso | Fuente |
|---|---|---|---|
| `--bg` | `#F2F1EE` | Fondo de página | D05 §6 |
| `--surface` | `#FFFFFF` | Tarjetas, tablas, diálogos | D05 §6 |
| `--label` | `#1C1A17` | Títulos y cuerpo | D05 §6 |
| `--label-2` | `#5E5A53` | Apoyo | D05 §6 |
| `--label-3` | `#6B665E` | Textos tenues (la tesis usa `#8B867D`, sin contraste) | D05 §10 prioridad 1, H01 |
| `--gold` / `--gold-h` | `#E4A844` / `#D39731` | Botón primario con texto oscuro, botón central | D05 §6 |
| `--link` | `#8A5A12` | Enlaces, pestaña activa y foco | D05 §6, §10 prioridad 3 |
| `--border` | `#E1DDD4` | Tarjetas | D05 §6 |
| `--stroke` | `#8F887C` | Campos (la tesis usa `#CFC9BE`, sin contraste) | D05 §10 prioridad 1, H02 |
| `--green` | `#276A2B` | Estados conformes | D05 §10 prioridad 1, H06 |
| `--orange` | `#8A4F00` | Estados de espera | D05 §10 prioridad 1, H06 |
| `--red` | `#B3261E` | Rechazos, faltantes | D05 §6 |
| `--blue` | `#1F5FA8` | En curso | D05 §6 |
| `--purple` | `#7A4F24` | Mantenimiento | D05 §6 |
| `--gray` | `#5E5A53` | Anulado, cerrado | D05 §6 |
| `--sidebar` | `#1C1A17` | Menú lateral y cabecera del teléfono | Tesis, D05 §5.1 |
| Tipografía | `--letra-…` de `_tipografia.scss` (Barlow; cifras en Barlow Semi Condensed) | Jerarquía | D05 §6, §10 prioridad 5 |

La asignación de cada estado del D03 §8 a un tono de `app-insignia-estado` (`exito`, `aviso`, `error`, `informativo`, `neutro`) se documenta aquí al programar cada módulo.

## 3. Tamaños y accesibilidad

| Regla | Escritorio | Teléfono (≤ 760 px) | Fuente |
|---|---|---|---|
| Botón normal / pequeño / grande | 38 / 30 / 46 px | 44 / 44 / 48 px | D05 §6, §8.5 |
| Botón de ícono | 36 px | 44 px | D05 §8.5 |
| Campo de texto | 40 px | 44 px | D05 §8.5 |
| Campos de la tabla de recepción | — | 44 px | D05 §8.5, H04 |
| Pestañas de la barra inferior | — | 56 px de alto, texto de 12 px | D05 §8.5 |
| Foco | Doble y visible, color `--enlace` | Igual | D05 §10 prioridad 3 |
| Datos obligatorios por ítem | Máximo tres | Igual | RNF02 |
| Color | Nunca como única señal: «Urgente» siempre con texto | Igual | D05 §10 prioridad 7, H12 |
| Fechas | `dd/mm/aaaa hh:mm`, hora de Lima, un solo formato | Igual | CG7, D05 H13 |
| Movimiento reducido, `role=alert` en errores, `aria-live` | Se conservan | Igual | D05 §6, §8.6 |

## 4. Navegación por perfil (armazón)

Componente `app-armazon` en `core/layout/armazon/`, como el de la tesis (ADR-21): menú lateral en escritorio (riel de íconos hasta 1100 px) y, en el teléfono, botón de menú y barra inferior, según el D05 §5.1. El menú de cada perfil sale de la matriz de permisos (`core/autorizacion/permisos.ts`): cada entrada de `core/layout/navegacion.ts` lleva el permiso que la habilita.

Diferencias con el D05 que trae el armazón de la tesis: los títulos de sección son fijos para todos los perfiles (**Operación**, **Gestión** y **Ayuda**); la barra inferior no tiene «Más», porque el menú completo se abre con el botón de la cabecera; y el Administrador también tiene barra inferior en el teléfono (Inicio y Pedidos). Las pantallas de módulos que aún no se construyen abren «Esta pantalla se construye en el módulo N» (`core/layout/rutas-pendientes.ts`).

| Perfil | Menú lateral | Barra inferior |
|---|---|---|
| Personal de Unidad Minera | Inicio, Pedidos, Nuevo pedido, Borradores, Recepción, Despachos, Mantenimiento; Ayuda: Notificaciones | Inicio, Pedidos, + Nuevo pedido, Recepción, Más |
| Personal de Oficina | Atención: Inicio, Bandeja de pendientes, Pedidos, Mis encargos, No enviados, Despachos, Mantenimiento; Gestión: Pedido por llamada, Vehículos, Notificaciones | Inicio, Bandeja, + Despacho, Pedidos, Más |
| Administrador | Consulta: Inicio, Pedidos, Despachos, Mantenimiento, Reportes; Administración: Usuarios, Catálogos, Vehículos, Parámetros, Auditoría, Notificaciones | — |

Reglas: insignia en «Más» cuando tiene avisos (D05 §10 prioridad 7); búsqueda global con «Ctrl K», no «⌘K» (H07); franja visible de «Sin conexión» (D05 §8.6); sin usuarios de demostración ni «Restablecer datos» (H08).

## 5. Componentes compartidos

En `src/app/shared/`, de presentación (`input()`/`output()`, `OnPush`, sin servicios de datos), copiados del frontend de la tesis (ADR-21).

| Pieza | Qué hace | Pantallas | Fuente |
|---|---|---|---|
| `app-aviso-error` | Mensaje literal de un rechazo del servidor sobre un formulario o una lista | Todas | D08 §3.3 |
| `app-marco-listado` | Filtros (`[filtros]`), error, progreso, estado vacío, tabla y paginador de 20 | Todas las listas | D06 §7.4 |
| `app-barra-filtros` | Barra de filtros única, con «Limpiar filtros» y cuántos hay activos | W07, W15, W22, W26, W27, W28 | CU-09.3 |
| `app-control-segmentado` | Opciones excluyentes en una pieza (filtro de estado) | W07, W11, W15 | D05 §6 |
| `app-selector-periodo` | Mes y año con flechas | W27 | CU-10.1 |
| `app-insignia-estado` | Estado con ícono y texto, nunca solo color | Todas las listas y detalles | D05 §10 prioridad 7, D03 §8 |
| `app-acciones-registro` | Menú de una fila: editar, desactivar o activar y acciones propias. Nunca eliminar | W29, W30, W21 | RN19 |
| `app-encabezado-pagina` | Título, subtítulo, enlace para volver y acciones de la pantalla | Todas | D05 §6 |
| `app-pestanas-ruta` | Pestañas que son rutas hijas | W09, W24 | D05 §6 |
| `app-estado-vacio` | Lista sin resultados, con su mensaje | Todas las listas | D05 §8.6 |
| `app-dialogo-confirmacion` | Confirmación que dice la consecuencia | Desactivar, activar, restablecer | D05 §8.6 |
| `app-visor-imagen` | Foto con ampliación | W08, W18, W20, W24 | ADR-16 |
| `app-cambios-evento` | Por dato, el valor anterior y el nuevo de un registro de auditoría | W28; después las líneas de tiempo | CU-09.4 CA4.2 |
| `DialogoEnvioBase` | Diálogo que envía un formulario; la página decide qué se guarda | W29, W30 | — |
| `app-dialogo-motivo` (`shared/dialogos/`) | Pide un motivo o comentario antes de anular, revertir o reevaluar | W08, W09, W13 | CU-02.6, CU-04.5 |
| `presentacion-pedido` (`shared/utils/`) | Cómo se escribe el estado de un pedido y de un ítem | Todas las de pedidos y atención | D03 §8 |
| `AccionesDeAtencion` (`shared/contratos/`) | Contrato para que el detalle del pedido pida registrar la lectura y atender un ítem sin importar la feature `atencion`, que lo implementa y la ruta lo entrega | W09 | ADR-21 |
| `EnvioFormulario`, `crearListadoPaginado`, `crearPedidoAlServidor` | Las tres formas de enviar y traer datos | Todas | skill `codigo-legible` |
| Pipes `fechaLima`, `etiquetaRol`, `errorCampo` | Fecha en hora de Lima, perfil y error de un campo | Todas | CG7 |
| `reducirImagen` (`shared/utils/`) | Foto comprimida antes de enviarla | W05, W20, W23, W33 | ADR-16, RNF05 |

Las pantallas no tienen estilos propios (ADR-21): además de estos componentes, usan las piezas de `src/styles/componentes/` (tarjeta con cabecera, índice lateral, lista de valores, alta en línea, banda, formulario). Catálogo con ejemplos: `skills/codigo-legible/references/sistema-visual.md`.

Del módulo 4, dentro de `features/pedidos/ui/` porque solo las usa esa feature: línea de tiempo, formulario de ítem con sugerencias y foto, tablas de pedidos e ítems y resumen. Pasan a `shared/` cuando otra feature las necesite, como ocurrió en el módulo 5 con el diálogo de motivo. El selector de responsables está en `features/atencion/ui/`.

## 6. Pantallas y sus componentes de página (propuesta)

Una página por pantalla en `features/<feature>/pages/` (clase `…Page`), salvo los modales, que viven en `features/<feature>/ui/` y se abren con `DialogosService`. Los nombres de página de las filas sin construir son propuesta. Rutas y perfiles: `docs/trazabilidad/pantallas.md`.

| Pantalla | Feature | Componente de página | Compartidos que usa |
|---|---|---|---|
| W01 Inicio de sesión | auth | `LoginPage` | aviso-error |
| W02 / W32 Inicio · Unidad minera | pedidos | `InicioMinaPage` (adaptable ≤760 px) | encabezado-pagina, insignia-estado, aviso-error |
| W03 Inicio · Oficina | atencion | `InicioOficinaPage` | encabezado-pagina, insignia-estado, aviso-error |
| W04 Inicio · Administrador | reportes-bandeja | `InicioAdministradorComponent` | — |
| W05 / W33 Nuevo pedido | pedidos | `NuevoPedidoPage` (también sin conexión), `FormularioItemComponent`, `DetallesItemComponent` | encabezado-pagina, aviso-error; piezas `.opciones-tarjeta`, `.bloque-item`, `.barra-acciones` |
| W06 Borradores | pedidos | `BorradoresPage` | encabezado-pagina, estado-vacio |
| W07 Pedidos | pedidos | `PedidosPage`, `TablaPedidosComponent` | marco-listado, barra-filtros, control-segmentado, insignia-estado |
| W08 Detalle · Unidad minera | pedidos | `DetallePedidoPage`, `ResumenPedidoComponent`, `TablaItemsComponent`, `LineaTiempoComponent`, `ListaConsultasComponent`, paneles y diálogos | encabezado-pagina, insignia-estado, visor-imagen; piezas `.linea-tiempo`, `.consulta`, `.columnas-de-detalle` |
| W09 Detalle · Oficina | pedidos (las acciones, de atencion) | `DetallePedidoPage` en modo oficina, `ListaLecturasComponent`; `AtencionDelPedidoService` | contrato `AccionesDeAtencion`, insignia-estado |
| W10 Decidir la atención | atencion | `DialogoDecisionComponent`, `CamposDecisionComponent`, `SelectorResponsablesComponent` (una estrategia por opción en el servidor) | `DialogoEnvioBase`; pieza `.opciones-tarjeta--rejilla` |
| W11 Bandeja de pendientes | atencion | `BandejaPage`, `ListaPendientesComponent` | control-segmentado, insignia-estado; pieza `.lista-valores` |
| W12 Mis encargos | atencion | `EncargosPage`, `DialogoCompraComponent` | marco-listado, insignia-estado |
| W13 No enviados | atencion | `NoEnviadosPage` | marco-listado, insignia-estado, dialogo-motivo |
| W14 Pedido por llamada | pedidos (es el formulario de W05) | `NuevoPedidoPage` en modo oficina, `OrigenDelPedidoComponent`, `CabeceraPedidoComponent` | encabezado-pagina, aviso-error |
| W15 Despachos | despachos | `ListaDespachosComponent` | tabla-paginada, barra-filtros |
| W16 Nuevo despacho | despachos | `NuevoDespachoComponent` | — |
| W17 Guía de despacho | despachos | `GuiaDespachoComponent` (A4 imprimible) | fechaLima |
| W18 Despacho en tránsito | despachos | `DetalleDespachoComponent` | linea-tiempo, dialogo-motivo |
| W19 Recepción | despachos | `RecepcionComponent` | etiqueta-estado |
| W20 Confirmar la recepción | despachos | `DialogoRecepcionComponent` | campo-foto |
| W21 Vehículos | despachos (módulo 8; usa la API del módulo 2) | `VehiculosPage` | marco-listado, insignia-estado |
| W22 Mantenimiento | mantenimiento | `ListaOrdenesComponent` | tabla-paginada, barra-filtros |
| W23 Reportar falla | mantenimiento | `ReportarFallaComponent` | campo-foto |
| W24 Orden de mantenimiento | mantenimiento | `DetalleOrdenComponent` | linea-tiempo, selector-responsables |
| W25 Notificaciones | reportes-bandeja | `NotificacionesComponent` | estado-vacio |
| W26 Búsqueda | reportes-bandeja | `BusquedaComponent` | tabla-paginada, barra-filtros |
| W27 Reportes e indicadores | reportes-bandeja | `ReportesComponent` | barra-filtros |
| W28 Auditoría | reportes-bandeja | `AuditoriaPage`, `TablaEventosComponent`, `DialogoEventoComponent` | encabezado-pagina, marco-listado, barra-filtros, cambios-evento; piezas `.ficha`, `.boton-enlace`, `.tabla-desplazable` |
| W29 Usuarios | auth | `UsuariosPage`, `TablaUsuariosComponent`, `DialogoUsuarioComponent`, `DialogoClaveTemporalComponent` | marco-listado, insignia-estado, acciones-registro, encabezado-pagina |
| W30 Catálogos | catalogos | `CatalogosPage` (`/catalogos/:catalogo`), `IndiceCatalogosComponent`, `AltaValorComponent`, `ListaValoresComponent`, `DialogoValorComponent` | encabezado-pagina, insignia-estado, aviso-error, estado-vacio; piezas `.indice`, `.lista-valores`, `.alta-en-linea` |
| W31 Parámetros | catalogos | `ParametrosPage`, `FormularioPlazosComponent` | encabezado-pagina, aviso-error; piezas `.tarjeta--con-cabecera`, `.banda--neutro` |

## 7. Cómo se mantiene este documento

- Al crear un componente compartido nuevo o cambiar uno, se actualiza la sección 5.
- Si una pantalla termina con otra composición, se corrige su fila en la sección 6.
- Un cambio de color, tamaño o navegación se registra aquí antes de tocar los estilos (skill `actualizar-docs`).
