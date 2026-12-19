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

Valores del D05 §6 **con las correcciones de accesibilidad del D05 §10** ya aplicadas. Se declaran una vez como variables CSS en `src/styles/_variables.scss` (propuesta) y el tema de Material las usa.

| Variable (propuesta) | Valor | Uso | Fuente |
|---|---|---|---|
| `--fondo` | `#F2F1EE` | Fondo de página | D05 §6 |
| `--superficie` | `#FFFFFF` | Tarjetas | D05 §6 |
| `--texto-1` | `#1C1A17` | Títulos y cuerpo | D05 §6 |
| `--texto-2` | `#5E5A53` | Apoyo | D05 §6 |
| `--texto-3` | `#6B665E` | Textos tenues (antes `#8B867D`, sin contraste) | D05 §10 prioridad 1, H01 |
| `--acento` / `--acento-hover` | `#E4A844` / `#D39731` | Botón primario con texto oscuro, botón central | D05 §6 |
| `--enlace` | `#8A5A12` | Enlaces, pestaña activa y foco | D05 §6, §10 prioridad 3 |
| `--borde-tarjeta` | `#E1DDD4` | Tarjetas | D05 §6 |
| `--borde-campo` | `#8F887C` | Campos (antes `#CFC9BE`, sin contraste) | D05 §10 prioridad 1, H02 |
| `--estado-verde` | `#276A2B` | Estados conformes | D05 §10 prioridad 1, H06 |
| `--estado-naranja` | `#8A4F00` | Estados de espera | D05 §10 prioridad 1, H06 |
| `--estado-rojo` | `#B3261E` | Rechazos, faltantes | D05 §6 |
| `--estado-azul` | `#1F5FA8` | En curso | D05 §6 |
| `--estado-cafe` | `#7A4F24` | Mantenimiento | D05 §6 |
| `--estado-gris` | `#5E5A53` | Anulado, cerrado | D05 §6 |
| Tipografía | 15 px en campos, 13 y 12 px de apoyo, 26 px en títulos; mínimo 12 px en la barra inferior y 13 px en apoyos de móvil | Jerarquía | D05 §6, §10 prioridad 5 |

La asignación de cada estado del D03 §8 a un color es **propuesta**: se fija en el componente `app-etiqueta-estado` y se documenta aquí al programarlo.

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

Componente `app-armazon` (propuesta) en `core/layout/`: menú lateral en escritorio y barra inferior de 5 pestañas en el teléfono, según el D05 §5.1.

| Perfil | Menú lateral | Barra inferior |
|---|---|---|
| Personal de Unidad Minera | Inicio, Pedidos, Nuevo pedido, Borradores, Recepción, Despachos, Mantenimiento; Ayuda: Notificaciones | Inicio, Pedidos, + Nuevo pedido, Recepción, Más |
| Personal de Oficina | Atención: Inicio, Bandeja de pendientes, Pedidos, Mis encargos, No enviados, Despachos, Mantenimiento; Gestión: Pedido por llamada, Vehículos, Notificaciones | Inicio, Bandeja, + Despacho, Pedidos, Más |
| Administrador | Consulta: Inicio, Pedidos, Despachos, Mantenimiento, Reportes; Administración: Usuarios, Catálogos, Vehículos, Parámetros, Auditoría, Notificaciones | — |

Reglas: insignia en «Más» cuando tiene avisos (D05 §10 prioridad 7); búsqueda global con «Ctrl K», no «⌘K» (H07); franja visible de «Sin conexión» (D05 §8.6); sin usuarios de demostración ni «Restablecer datos» (H08).

## 5. Componentes compartidos (propuesta)

En `src/app/shared/`, de presentación (`input()`/`output()`, `OnPush`, sin servicios de datos). Se crean cuando la primera pantalla los necesita, no antes.

| Componente | Base de Material | Entradas → salidas | Pantallas | Fuente |
|---|---|---|---|---|
| `app-etiqueta-estado` | — (span con tinte) | `estado` | Todas las listas y detalles | D05 §6, §8.6; D03 §8 |
| `app-tabla-paginada` | `mat-table`, `mat-paginator`, `mat-sort` | `columnas`, `datos`, `total` → `pagina` | W07, W11–W13, W15, W21, W22, W26, W28 | D06 §7.4 |
| `app-barra-filtros` | `mat-form-field`, `mat-select`, `mat-datepicker` | `filtros` → `cambio` | W07, W15, W22, W26, W27, W28 | CU-09.3 |
| `app-estado-vacio` | — | `mensaje`, `accion` | Todas las listas | D05 §8.6 |
| `app-franja-conexion` | — | `enLinea` | Todas | D05 §8.6, ADR-05 |
| `app-dialogo-motivo` | `MatDialog` | `titulo`, `opciones` → `motivo` | Anular ítem, pedido o despacho; no enviar; postergar | D05 §8.6 (motivo obligatorio, sin confirmaciones genéricas) |
| `app-selector-responsables` | `mat-autocomplete`, `mat-chip-grid` | `usuarios` → `seleccion` | W10, W12, W24 | CU-04.2 |
| `app-campo-foto` | `input type=file` | → `archivo` comprimido a 1 MB | W05, W20, W23, W33 | ADR-16, RNF05 |
| `app-linea-tiempo` | `mat-list` | `eventos` | W08, W09, W18, W24 | CU-09.2 |
| `app-resumen-items` | — | `items` | W07, W08, W09 | CU-04.8 CA8.1 |
| `app-campo-sugerencias` | `mat-autocomplete` | `texto` → `seleccion` | W05, W14, W33 | CU-02.2 |
| `app-dialogo-confirmacion` | `MatDialog` | `titulo`, `mensaje`, `textoConfirmar` → `true` | Desactivar, activar y restablecer (W29); cada módulo lo reutiliza | D05 §8.6 (dice la consecuencia, no «¿está seguro?») |
| Pipe `fechaLima` | — | `fecha` → `dd/mm/aaaa hh:mm` | Todas | CG7 |

*`app-tabla-paginada` recibe `datos`, `columnas`, `total` e `indice` y emite `pagina`; las columnas (`matColumnDef`) las declara quien la usa, dentro de la etiqueta. Hasta 1100 px de ancho cada fila se muestra como tarjeta: las celdas declaran `data-etiqueta`. Construidos en el módulo 1: `app-etiqueta-estado`, `app-estado-vacio`, `app-franja-conexion`, `app-tabla-paginada`, `app-dialogo-confirmacion` y el pipe `fechaLima`.*

## 6. Pantallas y sus componentes de página (propuesta)

Una página por pantalla en `features/<feature>/pages/`, salvo los modales, que viven en `features/<feature>/ui/` y se abren con `MatDialog`. Rutas y perfiles: `docs/trazabilidad/pantallas.md`.

| Pantalla | Feature | Componente de página | Compartidos que usa |
|---|---|---|---|
| W01 Inicio de sesión | core/auth | `InicioSesionComponent` | — |
| W02 / W32 Inicio · Unidad minera | pedidos | `InicioMinaComponent` (adaptable ≤760 px) | etiqueta-estado, resumen-items |
| W03 Inicio · Oficina | atencion | `InicioOficinaComponent` | etiqueta-estado |
| W04 Inicio · Administrador | reportes-bandeja | `InicioAdministradorComponent` | — |
| W05 / W33 Nuevo pedido | pedidos | `NuevoPedidoComponent` (también sin conexión) | campo-sugerencias, campo-foto, franja-conexion |
| W06 Borradores | pedidos | `BorradoresComponent` | estado-vacio |
| W07 Pedidos | pedidos | `ListaPedidosComponent` | tabla-paginada, barra-filtros, etiqueta-estado, resumen-items |
| W08 Detalle · Unidad minera | pedidos | `DetallePedidoMinaComponent` | linea-tiempo, etiqueta-estado, dialogo-motivo |
| W09 Detalle · Oficina | atencion | `DetallePedidoOficinaComponent` | linea-tiempo, etiqueta-estado |
| W10 Decidir la atención | atencion | `DialogoDecisionComponent` (Strategy por opción, agrupado en «Atender» y «No atender ahora», D05 §10 prioridad 6) | selector-responsables, dialogo-motivo |
| W11 Bandeja de pendientes | atencion | `BandejaPendientesComponent` | tabla-paginada, etiqueta-estado |
| W12 Mis encargos | atencion | `MisEncargosComponent` | tabla-paginada |
| W13 No enviados | atencion | `NoEnviadosComponent` | tabla-paginada |
| W14 Pedido por llamada | atencion | `PedidoPorLlamadaComponent` | campo-sugerencias |
| W15 Despachos | despachos | `ListaDespachosComponent` | tabla-paginada, barra-filtros |
| W16 Nuevo despacho | despachos | `NuevoDespachoComponent` | — |
| W17 Guía de despacho | despachos | `GuiaDespachoComponent` (A4 imprimible) | fechaLima |
| W18 Despacho en tránsito | despachos | `DetalleDespachoComponent` | linea-tiempo, dialogo-motivo |
| W19 Recepción | despachos | `RecepcionComponent` | etiqueta-estado |
| W20 Confirmar la recepción | despachos | `DialogoRecepcionComponent` | campo-foto |
| W21 Vehículos | despachos | `VehiculosComponent` | tabla-paginada |
| W22 Mantenimiento | mantenimiento | `ListaOrdenesComponent` | tabla-paginada, barra-filtros |
| W23 Reportar falla | mantenimiento | `ReportarFallaComponent` | campo-foto |
| W24 Orden de mantenimiento | mantenimiento | `DetalleOrdenComponent` | linea-tiempo, selector-responsables |
| W25 Notificaciones | reportes-bandeja | `NotificacionesComponent` | estado-vacio |
| W26 Búsqueda | reportes-bandeja | `BusquedaComponent` | tabla-paginada, barra-filtros |
| W27 Reportes e indicadores | reportes-bandeja | `ReportesComponent` | barra-filtros |
| W28 Auditoría | reportes-bandeja | `AuditoriaComponent` | tabla-paginada, barra-filtros |
| W29 Usuarios | catalogos-usuarios | `UsuariosComponent` | tabla-paginada |
| W30 Catálogos | catalogos-usuarios | `CatalogosComponent` | tabla-paginada |
| W31 Parámetros | catalogos-usuarios | `ParametrosComponent` | — |

## 7. Cómo se mantiene este documento

- Al crear un componente compartido nuevo o cambiar uno, se actualiza la sección 5.
- Si una pantalla termina con otra composición, se corrige su fila en la sección 6.
- Un cambio de color, tamaño o navegación se registra aquí antes de tocar los estilos (skill `actualizar-docs`).
