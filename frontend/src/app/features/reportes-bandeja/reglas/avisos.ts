import { Notificacion, TipoDeAviso } from '@models/notificacion.model';
import { escribirTiempoTranscurrido } from '@shared/utils/fecha-hora';

const ICONO_POR_TIPO: Readonly<Record<TipoDeAviso, string>> = {
  PEDIDO_NUEVO: 'inventory_2',
  PEDIDO_URGENTE: 'priority_high',
  ASIGNACION: 'assignment_ind',
  CONSULTA: 'help',
  RESPUESTA_CONSULTA: 'question_answer',
  NO_ENVIO: 'block',
  POSTERGACION: 'event',
  ANULACION_ITEM: 'cancel',
  DESPACHO: 'local_shipping',
  FALTANTE: 'report_problem',
  ORDEN_MANTENIMIENTO: 'build',
  ALERTA_PLAZO: 'alarm',
};

/** Una fila de la W25. */
export interface FilaDeAviso {
  aviso: Notificacion;
  icono: string;
  /** «Hace 4 min · Bomba de agua detenida». */
  detalle: string;
  /** Lo urgente sin leer lleva la barra a la izquierda, como en el prototipo. */
  destacada: boolean;
}

/** Ejemplo: un pedido urgente de hace 4 minutos → detalle «Hace 4 min · Bomba de agua detenida». */
export function convertirEnFilaDeAviso(aviso: Notificacion, ahoraEnMilisegundos: number): FilaDeAviso {
  const hace = escribirTiempoTranscurrido(aviso.fecha_creacion, ahoraEnMilisegundos); // 'hace 4 min'
  const conMayuscula = hace.charAt(0).toUpperCase() + hace.slice(1); // 'Hace 4 min'
  const esUrgente = aviso.tipo === 'PEDIDO_URGENTE' || aviso.tipo === 'ALERTA_PLAZO';
  return {
    aviso,
    icono: ICONO_POR_TIPO[aviso.tipo],
    detalle: `${conMayuscula} · ${aviso.mensaje}`,
    destacada: esUrgente && !aviso.leida,
  };
}
