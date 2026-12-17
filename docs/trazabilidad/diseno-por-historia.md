# Diseño por historia

| Historia | Requerimientos | Clases principales (D08 §10) | Figuras D08 | Tablas, funciones y vistas (D07 §14) |
|---|---|---|---|---|
| HU01 Acceder al sistema y administrar usuarios y catálogos | RF01–RF04, RF48–RF50 | SesionViewSet, UsuarioViewSet, Usuario, Rol, PermisoPorPerfil, AuthService, guards | 1, 2, 6, 7 | usuario, rol, unidad_medida, categoria_item, item_catalogo, motivo_no_envio, frente_area, tipo_equipo, tipo_vehiculo, taller_externo, parametro_sistema |
| HU02 Registrar y gestionar los pedidos | RF05–RF13 | PedidoViewSet, RegistrarPedido, EditarItem, AnularItem, AnularPedido, GeneradorCodigo, BorradoresService, SincronizacionService | 3, 7, 8, 14 | pedido, pedido_item, item_catalogo, consulta_item, historial_estado_pedido, contador_correlativo |
| HU03 Recibir y leer los pedidos | RF14, RF15 | MarcarLeido, PedidoRepositorio.bandeja_oficina, CalculadoraEstadoPedido | 3, 9, 15 | pedido_lectura, pedido, historial_estado_pedido |
| HU04 Decidir y gestionar la atención de cada ítem | RF16–RF23 | DecidirAtencionItem, 7 estrategias, AsignarResponsables, MarcarComprado, RevertirDecision, ReevaluarNoEnviado, MaquinaEstadoItem | 3, 9, 14, 15 | pedido_item, asignacion_item, consulta_item, historial_estado_item, motivo_no_envio, calcular_estado_pedido, v_pedido_resumen |
| HU05 Despachar con vehículo, conductor y guía | RF24–RF28, RF54 | DespachoViewSet, RegistrarDespacho, GenerarGuia, ConfirmarSalida, AnularDespacho, DivisorLineas, MaquinaEstadoDespacho | 4, 10, 17 | despacho, despacho_detalle, vehiculo, chofer, tipo_vehiculo, v_vehiculo, contador_correlativo |
| HU06 Confirmar la recepción y resolver faltantes | RF29–RF31 | ConfirmarRecepcion, GenerarReposicion, DivisorLineas | 4, 11, 14 | despacho_detalle (recepción), pedido_item (líneas de división y reposición), historial_estado_item |
| HU07 Seguir los equipos en mantenimiento | RF32–RF40 | OrdenViewSet, ReportarFalla, CambiarEtapaOrden, DarDeBajaEquipo, MaquinaEstadoOrden, Responsable, CalculadoraTiempos | 5, 12, 16 | equipo, tipo_equipo, orden_mantenimiento, historial_estado_orden, taller_externo, v_equipo_ubicacion, v_tiempo_etapa_orden |
| HU08 Recibir notificaciones y alertas | RF41–RF43 | SuscriptorNotificaciones, FabricaMensajes, CanalBandeja, CanalWebPush, comandos de cron, NotificacionesPushService | 6, 7, 13 | notificacion, suscripcion_push, parametro_sistema |
| HU09 Consultar el historial y la auditoría | RF44–RF47 | SuscriptorAuditoria, ReceptorSesion, AuditoriaRepositorio, EventoAuditoria | 2, 6 | evento_auditoria, historial_estado_pedido, historial_estado_item, historial_estado_orden |
| HU10 Obtener reportes e indicadores | RF51–RF53 | Paquete apps.reportes sobre las vistas del D07 | 1 | v_pedido_resumen, v_tiempo_etapa_orden, historiales, índices de consulta |
| HT02 Crear el esquema inicial | RNF12, RNF17, RNF18 | — | — | Todo el esquema; siguiente_correlativo, rechazar_cambio, permisos (pruebas P01–P06, P23) |
