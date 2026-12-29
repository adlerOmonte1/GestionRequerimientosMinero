/**
 * Despachos, recepción y vehículos como los devuelve y recibe la API (`/despachos/` y
 * `/vehiculos/`, CU-05.1 a CU-06.3). Los campos llegan con sus nombres en `snake_case`.
 */
import { ClaseVehiculo } from './catalogo.model';
import { TipoPedido } from './pedido.model';

export type SentidoDespacho = 'HACIA_MINA' | 'HACIA_OFICINA';

export const ETIQUETA_SENTIDO: Readonly<Record<SentidoDespacho, string>> = {
  HACIA_MINA: 'Oficina → Unidad minera',
  HACIA_OFICINA: 'Unidad minera → Oficina',
};

/** Estados del despacho (D03 §8.4). */
export type EstadoDespacho = 'EN_TRANSITO' | 'RECIBIDO' | 'ANULADO';

/** Cómo llegó una línea; «pendiente» es que todavía no se recibe. */
export type EstadoRecepcion = 'PENDIENTE' | 'CONFORME' | 'FALTANTE' | 'DANADO' | 'DIFERENTE';

/** Lo que se puede hacer con un despacho; el servidor dice qué le toca a cada persona. */
export type AccionDeDespacho = 'recibir' | 'confirmar_salida' | 'anular';

export interface FiltroDespachos {
  estado: EstadoDespacho | null;
  sentido: SentidoDespacho | null;
}

/** Un ítem o un equipo que viaja. */
export interface LineaDeDespacho {
  id: number;
  tipo: 'ITEM' | 'EQUIPO';
  item_id: number | null;
  descripcion: string;
  pedido_codigo: string | null;
  orden_codigo: string | null;
  unidad: string | null;
  /** El estado del ítem o de la orden hoy, con su nombre para mostrar. */
  estado: string;
  estado_nombre: string;
  cantidad_enviada: string;
  /** Lo que había en almacén al despachar (HU05 CA2.3). */
  cantidad_disponible: string;
  cantidad_recibida: string | null;
  estado_recepcion: EstadoRecepcion;
  comentario_recepcion: string | null;
  fecha_recepcion: string | null;
  recibido_por: string | null;
  puede_reponer: boolean;
}

/** Una fila de la W15 y una tarjeta de la W19. */
export interface DespachoResumen {
  codigo: string;
  sentido: SentidoDespacho;
  estado: EstadoDespacho;
  estado_nombre: string;
  placa: string;
  tipo_vehiculo: string;
  conductor: string;
  fecha_hora_salida: string;
  fecha_hora_llegada: string | null;
  numero_bultos: number | null;
  motivo_sin_carga: string | null;
  version: number;
  cantidad_items: number;
  cantidad_equipos: number;
  lineas: LineaDeDespacho[];
}

export interface DespachoDetalle extends DespachoResumen {
  fecha_registro: string;
  registrado_por: string;
  observacion: string | null;
  motivo_anulacion: string | null;
  fecha_anulacion: string | null;
  anulado_por: string | null;
  pedidos: string[];
  acciones: AccionDeDespacho[];
}

export interface ItemDeGuia {
  numero: string;
  descripcion: string;
  pedido_codigo: string;
  cantidad: string;
  unidad: string;
}

export interface EquipoDeGuia {
  numero: string;
  nombre: string;
  orden_codigo: string;
}

/** Lo que se imprime (W17, CU-05.3 CA3.1). */
export interface GuiaDeDespacho {
  codigo: string;
  sentido: SentidoDespacho;
  estado: EstadoDespacho;
  estado_nombre: string;
  placa: string;
  tipo_vehiculo: string;
  conductor: string;
  fecha_hora_salida: string;
  numero_bultos: number | null;
  registrado_por: string;
  pedidos: string[];
  observacion: string | null;
  motivo_sin_carga: string | null;
  motivo_anulacion: string | null;
  items: ItemDeGuia[];
  equipos: EquipoDeGuia[];
}

export interface ItemADespachar {
  pedido_item_id: number;
  cantidad_enviada: string;
}

/** El cuerpo de `POST /despachos/` (W16). */
export interface DespachoNuevo {
  sentido: SentidoDespacho;
  vehiculo: number;
  chofer: number;
  fecha_hora_salida: string;
  numero_bultos: number | null;
  observacion: string | null;
  motivo_sin_carga: string | null;
  items: ItemADespachar[];
  /** Códigos de las órdenes de los equipos. */
  equipos: string[];
}

export interface LineaRecibida {
  detalle: number;
  cantidad_recibida: string;
  estado_recepcion: Exclude<EstadoRecepcion, 'PENDIENTE'>;
  comentario: string | null;
}

/** Una salida y su llegada en el historial de un vehículo (W21). */
export interface ViajeDeVehiculo {
  codigo: string;
  sentido: SentidoDespacho;
  estado: EstadoDespacho;
  estado_nombre: string;
  conductor: string;
  fecha_hora_salida: string;
  fecha_hora_llegada: string | null;
}

export interface Conductor {
  id: number;
  nombres: string;
  apellidos: string;
  /** La unidad minera no recibe DNI ni teléfono (HU05 CA1.5). */
  dni?: string | null;
  telefono?: string | null;
}

export type Titularidad = 'PROPIO' | 'ALQUILADO';

export interface Vehiculo {
  id: number;
  placa: string;
  tipo_vehiculo: number;
  tipo_vehiculo_nombre: string;
  clase: ClaseVehiculo;
  titularidad: Titularidad;
  propietario: string | null;
  conductor: Conductor;
  observacion: string | null;
  activo: boolean;
  viajes: number;
  ultimo_viaje: string | null;
  en_viaje: boolean;
}

export interface VehiculoNuevo {
  placa: string;
  tipo_vehiculo: number;
  titularidad: Titularidad;
  propietario: string | null;
  observacion: string | null;
  conductor: { nombres: string; apellidos: string; dni: string | null; telefono: string | null };
}

/** Lo que del ítem en almacén necesita la W16 (`GET /items/?estado=EN_ALMACEN`). */
export interface ItemEnAlmacen {
  id: number;
  descripcion: string;
  descripcion_reemplazo: string | null;
  cantidad: string;
  unidad_medida_nombre: string;
  pedido_codigo: string;
  tipo: TipoPedido;
  solicitante: string;
}
