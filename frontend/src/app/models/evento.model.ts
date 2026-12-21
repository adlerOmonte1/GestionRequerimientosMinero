/**
 * Un registro de la auditoría, como lo devuelve `GET /auditoria/` (CU-09.4). Los campos llegan del
 * servidor con sus nombres en `snake_case`: no se renombran. Solo se lee: nada lo modifica.
 */

export type AccionEvento =
  | 'CREAR'
  | 'MODIFICAR'
  | 'CAMBIAR_ESTADO'
  | 'ANULAR'
  | 'DESACTIVAR'
  | 'INICIAR_SESION'
  | 'SESION_FALLIDA';

export const ETIQUETA_ACCION: Readonly<Record<AccionEvento, string>> = {
  CREAR: 'Creación',
  MODIFICAR: 'Cambio',
  CAMBIAR_ESTADO: 'Cambio de estado',
  ANULAR: 'Anulación',
  DESACTIVAR: 'Desactivación',
  INICIAR_SESION: 'Inicio de sesión',
  SESION_FALLIDA: 'Inicio de sesión fallido',
};

export const ACCIONES_EVENTO = Object.keys(ETIQUETA_ACCION) as AccionEvento[];

/** Un dato que cambió: `{ campo: 'valor', anterior: '45', nuevo: '30' }`. */
export interface CambioEvento {
  campo: string;
  anterior: unknown;
  nuevo: unknown;
}

export interface Evento {
  id: number;
  fecha_hora: string;
  usuario: number | null;
  usuario_nombre: string | null;
  usuario_nombre_corto: string | null;
  accion: AccionEvento;
  entidad: string;
  entidad_id: number;
  codigo_entidad: string | null;
  referencia: string;
  cambios: CambioEvento[];
  motivo: string | null;
  direccion_ip: string | null;
}

/** Los filtros de la W28; los vacíos no se envían. Las fechas van como `aaaa-mm-dd`. */
export interface FiltroAuditoria {
  buscar: string;
  usuario: number | null;
  entidad: string;
  accion: AccionEvento | null;
  desde: string;
  hasta: string;
}
