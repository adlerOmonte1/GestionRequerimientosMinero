/** Qué clase de aviso es; lo decide el servidor (CU-08.1). */
export type TipoDeAviso =
  | 'PEDIDO_NUEVO'
  | 'PEDIDO_URGENTE'
  | 'ASIGNACION'
  | 'CONSULTA'
  | 'RESPUESTA_CONSULTA'
  | 'NO_ENVIO'
  | 'POSTERGACION'
  | 'ANULACION_ITEM'
  | 'DESPACHO'
  | 'FALTANTE'
  | 'ORDEN_MANTENIMIENTO'
  | 'ALERTA_PLAZO';

/** Un aviso de la bandeja (W25). */
export interface Notificacion {
  id: number;
  tipo: TipoDeAviso;
  titulo: string;
  mensaje: string;
  /** La pantalla del registro, por ejemplo `/pedidos/PED-2026-00001` (CA2.2). */
  enlace: string;
  fecha_creacion: string;
  leida: boolean;
}

/** Lo que entrega el navegador al suscribirse a Web Push, tal como lo pide la API. */
export interface SuscripcionDelNavegador {
  endpoint: string;
  keys: { p256dh: string; auth: string };
}
