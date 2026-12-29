/**
 * Los indicadores y reportes como los devuelve `reportes/` (CU-10.1 y CU-10.2). Los tiempos van en
 * segundos y los porcentajes de 0 a 100; `null` es «sin datos», nunca cero (CA2.2).
 */
import { EtapaDeOrden } from './mantenimiento.model';
import { EstadoPedido, TipoPedido } from './pedido.model';

export type CodigoIndicador = 'I1' | 'I2' | 'I3' | 'I4' | 'I5' | 'I6' | 'I7';

/** El rango de fechas `aaaa-mm-dd`; una fecha vacía deja ese extremo abierto. */
export interface Periodo {
  desde: string;
  hasta: string;
}

export interface Indicador {
  codigo: CodigoIndicador;
  unidad: 'duracion' | 'porcentaje';
  valor: number | null;
  numerador: number;
  denominador: number | null;
}

export interface PedidosPorEstado {
  estado: EstadoPedido;
  cantidad: number;
}

export interface PedidosPorTipo {
  tipo: TipoPedido;
  pedidos: number;
  lectura: number | null;
  atencion: number | null;
  faltantes: number | null;
}

export interface TiempoPorEtapa {
  etapa: EtapaDeOrden;
  duracion: number | null;
}

export interface Indicadores {
  desde: string | null;
  hasta: string | null;
  pedidos_enviados: number;
  indicadores: Indicador[];
  pedidos_por_estado: PedidosPorEstado[];
  pedidos_por_tipo: PedidosPorTipo[];
  mantenimiento_por_etapa: TiempoPorEtapa[];
}

export type TipoDeReporte =
  | 'pedidos-por-estado'
  | 'tiempos-de-lectura-y-atencion'
  | 'faltantes-por-despacho'
  | 'despachos-por-vehiculo'
  | 'tiempos-de-mantenimiento';

export const ETIQUETA_REPORTE: Readonly<Record<TipoDeReporte, string>> = {
  'pedidos-por-estado': 'Pedidos por estado',
  'tiempos-de-lectura-y-atencion': 'Tiempos de lectura y de atención',
  'faltantes-por-despacho': 'Faltantes por despacho',
  'despachos-por-vehiculo': 'Despachos por vehículo',
  'tiempos-de-mantenimiento': 'Tiempos de mantenimiento',
};

export const TIPOS_DE_REPORTE = Object.keys(ETIQUETA_REPORTE) as TipoDeReporte[];

export type TipoDeColumna =
  | 'texto'
  | 'entero'
  | 'decimal'
  | 'porcentaje'
  | 'fecha'
  | 'fecha_hora'
  | 'duracion';

export interface ColumnaDeReporte {
  clave: string;
  titulo: string;
  tipo: TipoDeColumna;
}

export type CeldaDeReporte = string | number | null;
export type FilaDeReporte = Record<string, CeldaDeReporte>;

/** Un reporte sin datos llega sin filas y sin totales (CA1.2). */
export interface Reporte {
  titulo: string;
  columnas: ColumnaDeReporte[];
  filas: FilaDeReporte[];
  totales: FilaDeReporte | null;
}
