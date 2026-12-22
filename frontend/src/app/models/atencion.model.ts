/**
 * La atención en la oficina como la devuelve y recibe la API (`/pedidos/bandeja/`, `/items/` y sus
 * acciones; CU-03.1 a CU-04.6). Los campos llegan con sus nombres en `snake_case`: no se renombran.
 */
import { ConsultaDeItem, EstadoItem, TipoPedido } from './pedido.model';

export type OpcionDeDecision =
  | 'COMPRAR'
  | 'STOCK'
  | 'PARCIAL'
  | 'REEMPLAZO'
  | 'POSTERGAR'
  | 'CONSULTAR'
  | 'NO_ENVIAR';

/** Lo que se hace con un ítem desde el detalle, «Mis encargos» o «No enviados». */
export type AccionDeAtencion = 'decidir' | 'asignar' | 'comprar' | 'revertir' | 'reevaluar';

/** Cómo sale un sustituto: comprado o de lo que hay. */
export type FormaDelSustituto = 'COMPRAR' | 'STOCK';

/** Lo que viaja en `POST /items/{id}/decidir/`: solo los campos de la opción elegida. */
export interface DecisionDeItem {
  opcion: OpcionDeDecision;
  responsables?: number[];
  sustituto?: string;
  forma?: FormaDelSustituto;
  pregunta?: string;
  motivo_no_envio?: number | null;
  comentario?: string;
  motivo_postergacion?: string;
  fecha_prevista?: string | null;
  partes?: ParteDeAtencion[];
}

/** Una de las dos partes de una atención parcial. */
export interface ParteDeAtencion extends DecisionDeItem {
  cantidad: string | null;
}

export interface DatosDeCompra {
  fecha_hora_compra: string | null;
  proveedor: string | null;
}

export interface PedidoSinLeer {
  codigo: string;
  tipo: TipoPedido;
  solicitante: string;
  fecha_registro: string;
  cantidad_items: number;
}

/** Un ítem con lo que hace falta saber de su pedido. */
export interface ItemConSuPedido {
  id: number;
  version: number;
  descripcion: string;
  cantidad: string;
  unidad_medida_nombre: string;
  finalidad_uso: string | null;
  estado: EstadoItem;
  pedido_codigo: string;
  tipo: TipoPedido;
  solicitante: string;
  fecha_registro: string;
  fecha_necesaria: string;
  fecha_prevista: string | null;
}

export interface ItemPendiente extends ItemConSuPedido {
  consulta: ConsultaDeItem | null;
}

/** Los grupos de la W11. */
export interface Bandeja {
  sin_leer: PedidoSinLeer[];
  sin_decision: ItemPendiente[];
  consultas_respondidas: ItemPendiente[];
  en_consulta: ItemPendiente[];
  postergados_vencidos: ItemPendiente[];
  faltantes: ItemPendiente[];
}

/** Una fila de «Mis encargos» (W12) o de «No enviados» (W13). */
export interface ItemAtendido extends ItemConSuPedido {
  motivo_no_envio_nombre: string | null;
  comentario_no_envio: string | null;
  fecha_hora_compra: string | null;
  proveedor: string | null;
  decidido_por: string | null;
  fecha_decision: string | null;
  responsables: string[];
}

export interface FiltroItemsAtendidos {
  estado: EstadoItem | null;
  mis_encargos: boolean | null;
}
