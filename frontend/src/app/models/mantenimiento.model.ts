/**
 * Equipos y órdenes de mantenimiento, como los devuelve la API (`/equipos/` y `/ordenes/`, CU-07.1
 * a CU-07.8). Los campos llegan con sus nombres en `snake_case`: no se renombran.
 */

/** Estados de la orden (D03 §8.2), en el orden en que la recorre un equipo. */
export type EstadoOrden =
  | 'REPORTADO'
  | 'EN_TRASLADO_A_OFICINA'
  | 'EN_OFICINA'
  | 'EN_TALLER'
  | 'EN_ALMACEN'
  | 'EN_TRASLADO_A_MINA'
  | 'EN_OPERACION'
  | 'DADO_DE_BAJA';

export const ETIQUETA_ESTADO_ORDEN: Readonly<Record<EstadoOrden, string>> = {
  REPORTADO: 'Reportado',
  EN_TRASLADO_A_OFICINA: 'En traslado a la oficina',
  EN_OFICINA: 'En la oficina',
  EN_TALLER: 'En el taller',
  EN_ALMACEN: 'En almacén',
  EN_TRASLADO_A_MINA: 'En traslado a la unidad minera',
  EN_OPERACION: 'En operación',
  DADO_DE_BAJA: 'Dado de baja',
};

/** Lo que se puede registrar en una orden; el servidor dice cuáles le tocan a cada persona. */
export type AccionDeOrden =
  | 'resolver_en_mina'
  | 'entregar_al_taller'
  | 'no_requiere_taller'
  | 'recoger_del_taller'
  | 'dar_de_baja';

/** «Abiertas / Cerradas / Todas» (W22). */
export type SituacionOrden = 'abiertas' | 'cerradas';

export interface FiltroOrdenes {
  situacion: SituacionOrden | null;
  estado: EstadoOrden | null;
  tipo_equipo: number | null;
}

/** Una fila de la lista de órdenes (W22). */
export interface OrdenResumen {
  codigo: string;
  equipo: number;
  equipo_nombre: string;
  falla_observada: string;
  fecha_reporte: string;
  detiene_operacion: boolean;
  estado: EstadoOrden;
  fecha_cierre: string | null;
  version: number;
  fuera_de_operacion_segundos: number;
}

/** Un cambio de estado de la orden, del más antiguo al más reciente (CU-07.2 CA2.5). */
export interface EntradaDeOrden {
  estado_anterior: EstadoOrden | null;
  estado_nuevo: EstadoOrden;
  evento: string;
  comentario: string | null;
  fecha_hora: string;
  usuario: string | null;
  responsable: string | null;
  taller: string | null;
  despacho_id: number | null;
}

export interface OrdenDetalle extends OrdenResumen {
  posible_causa: string | null;
  fecha_falla: string;
  tiene_foto: boolean;
  taller_externo: number | null;
  taller_nombre: string | null;
  comentario_recojo: string | null;
  reportado_por: string;
  /** Quién tiene el equipo en su etapa actual (CA8.1). */
  responsable: string | null;
  historial: EntradaDeOrden[];
  acciones: AccionDeOrden[];
}

export type EtapaDeOrden =
  | 'ESPERA_EN_MINA'
  | 'TRASLADO_A_OFICINA'
  | 'ESPERA_EN_OFICINA'
  | 'TALLER'
  | 'ALMACEN'
  | 'TRASLADO_A_MINA';

/** Las etapas en su orden, con el nombre de las tarjetas de la W22 y la W24. */
export const ETIQUETA_ETAPA: Readonly<Record<EtapaDeOrden, string>> = {
  ESPERA_EN_MINA: 'Espera en la unidad minera',
  TRASLADO_A_OFICINA: 'Traslado a la oficina',
  ESPERA_EN_OFICINA: 'Espera en la oficina',
  TALLER: 'Taller',
  ALMACEN: 'Almacén',
  TRASLADO_A_MINA: 'Traslado a la unidad minera',
};

export interface TiempoDeEtapa {
  etapa: EtapaDeOrden;
  /** `null` si el equipo no pasó por la etapa (CA7.3). */
  segundos: number | null;
  en_curso: boolean;
}

export interface TiemposDeOrden {
  total_segundos: number;
  en_curso: boolean;
  etapas: TiempoDeEtapa[];
}

export interface Equipo {
  id: number;
  /** «Generador 5 kW · EQ-01»: tipo, marca, modelo y código. */
  nombre: string;
  tipo_equipo: number;
  tipo_equipo_nombre: string;
  marca: string | null;
  modelo: string | null;
  codigo_interno: string | null;
  numero_serie: string | null;
  activo: boolean;
  fecha_baja: string | null;
  motivo_baja: string | null;
  orden_abierta: { codigo: string; estado: EstadoOrden } | null;
}

/** Dónde está cada equipo con una orden abierta (CU-07.8 CA8.1). */
export interface UbicacionDeEquipo {
  codigo: string;
  estado: EstadoOrden;
  detiene_operacion: boolean;
  equipo: number;
  equipo_nombre: string;
  tipo_equipo: number;
  ubicacion: string;
  taller_nombre: string | null;
  responsable: string | null;
  fuera_de_operacion_segundos: number;
}

export interface EquipoNuevo {
  tipo_equipo: number | null;
  marca: string | null;
  modelo: string | null;
  codigo_interno: string | null;
  numero_serie: string | null;
}

/** El reporte de una falla (W23). La foto va aparte, como archivo. */
export interface FallaNueva {
  equipo: number;
  falla_observada: string;
  posible_causa: string | null;
  fecha_falla: string;
  detiene_operacion: boolean;
}

/** Quién hace una entrega o un recojo: una persona del sistema, un tercero o ambos (CU-07.3). */
export interface Responsable {
  responsable: number | null;
  responsable_tercero: string | null;
}

export interface CambioDeEtapa extends Partial<Responsable> {
  evento: AccionDeOrden;
  comentario?: string | null;
  taller_externo?: number | null;
}

export interface BajaDeEquipo extends Responsable {
  motivo: string;
}
