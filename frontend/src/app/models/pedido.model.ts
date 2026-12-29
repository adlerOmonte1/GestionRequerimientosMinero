/**
 * Los pedidos como los devuelve y recibe la API (`/pedidos/` e `/items/`, CU-02.1 a CU-02.8). Los
 * campos llegan del servidor con sus nombres en `snake_case`: no se renombran.
 */

export type TipoPedido = 'REGULAR' | 'SEMANAL_VIVERES' | 'URGENTE';

export type EstadoPedido =
  | 'ENVIADO'
  | 'LEIDO'
  | 'EN_ATENCION'
  | 'DESPACHO_PARCIAL'
  | 'DESPACHADO'
  | 'RECIBIDO_CON_PENDIENTES'
  | 'CERRADO'
  | 'ANULADO';

export type EstadoItem =
  | 'REGISTRADO'
  | 'EN_CONSULTA'
  | 'POR_COMPRAR'
  | 'EN_ALMACEN'
  | 'POSTERGADO'
  | 'DESPACHADO'
  | 'RECIBIDO'
  | 'RECIBIDO_CON_OBSERVACION'
  | 'FALTANTE'
  | 'NO_ENVIADO'
  | 'ANULADO';

export type CanalPedido = 'SISTEMA' | 'LLAMADA' | 'MENSAJERIA';

export const ETIQUETA_TIPO: Readonly<Record<TipoPedido, string>> = {
  REGULAR: 'Regular',
  SEMANAL_VIVERES: 'Semanal de víveres',
  URGENTE: 'Urgente',
};

export const TIPOS_DE_PEDIDO = Object.keys(ETIQUETA_TIPO) as TipoPedido[];

export const ETIQUETA_ESTADO_PEDIDO: Readonly<Record<EstadoPedido, string>> = {
  ENVIADO: 'Enviado, sin leer',
  LEIDO: 'Leído',
  EN_ATENCION: 'En atención',
  DESPACHO_PARCIAL: 'Despacho parcial',
  DESPACHADO: 'Despachado',
  RECIBIDO_CON_PENDIENTES: 'Recibido con pendientes',
  CERRADO: 'Cerrado',
  ANULADO: 'Anulado',
};

export const ESTADOS_DE_PEDIDO = Object.keys(ETIQUETA_ESTADO_PEDIDO) as EstadoPedido[];

export const ETIQUETA_ESTADO_ITEM: Readonly<Record<EstadoItem, string>> = {
  REGISTRADO: 'Registrado',
  EN_CONSULTA: 'En consulta',
  POR_COMPRAR: 'Por comprar',
  EN_ALMACEN: 'En almacén',
  POSTERGADO: 'Postergado',
  DESPACHADO: 'Despachado',
  RECIBIDO: 'Recibido',
  RECIBIDO_CON_OBSERVACION: 'Recibido con observación',
  FALTANTE: 'Faltante',
  NO_ENVIADO: 'No enviado',
  ANULADO: 'Anulado',
};

export const ETIQUETA_CANAL: Readonly<Record<CanalPedido, string>> = {
  SISTEMA: 'Sistema',
  LLAMADA: 'Llamada',
  MENSAJERIA: 'Mensajería',
};

export interface LecturaDePedido {
  usuario: string;
  nombre: string;
  fecha_hora: string;
}

export interface ConsultaDeItem {
  id: number;
  pregunta: string;
  pregunto: string;
  fecha_pregunta: string;
  respuesta: string | null;
  respondio: string | null;
  fecha_respuesta: string | null;
}

export interface ConsultaPendiente extends ConsultaDeItem {
  item_id: number;
  item_descripcion: string;
  version: number;
}

export interface PedidoResumen {
  id: number;
  codigo: string;
  tipo: TipoPedido;
  estado: EstadoPedido;
  canal: CanalPedido;
  solicitante: string;
  es_propio: boolean;
  fecha_registro: string;
  fecha_necesaria: string;
  cantidad_items: number;
  resumen_items: string;
  lectura: LecturaDePedido | null;
  consultas_pendientes: ConsultaPendiente[];
}

export interface AccionesDeItem {
  puede_editar: boolean;
  puede_anular: boolean;
  puede_responder: boolean;
  /** Vacío para quien no es de la oficina o si el estado no admite decidir (CA1.9). */
  decisiones: string[];
  puede_asignar: boolean;
  puede_marcar_comprado: boolean;
  puede_revertir: boolean;
  puede_reevaluar: boolean;
}

export interface ResponsableDeItem {
  id: number;
  nombre: string;
}

/** Cada persona de la oficina que abrió el pedido (CU-03.2). */
export interface Lectura {
  usuario_id: number;
  nombre: string;
  fecha_hora: string;
}

export interface ItemPedido {
  numero: number;
  id: number;
  descripcion: string;
  cantidad: string;
  unidad_medida: number;
  unidad_medida_nombre: string;
  categoria_item: number | null;
  finalidad_uso: string | null;
  marca_preferida: string | null;
  medida_especificacion: string | null;
  equipo_destino: string | null;
  reemplaza_malogrado: boolean;
  perecible: boolean;
  observacion: string | null;
  tiene_foto: boolean;
  estado: EstadoItem;
  version: number;
  descripcion_reemplazo: string | null;
  motivo_no_envio_nombre: string | null;
  comentario_no_envio: string | null;
  motivo_postergacion: string | null;
  fecha_prevista: string | null;
  motivo_anulacion: string | null;
  fecha_anulacion: string | null;
  anulado_por: string | null;
  consultas: ConsultaDeItem[];
  responsables: ResponsableDeItem[];
  fecha_hora_compra: string | null;
  proveedor: string | null;
  /** En una línea dividida: el número de la que le dio origen, y los de las que salieron de ella. */
  numero_origen: number | null;
  numeros_derivados: number[];
  /** Cómo nació esta línea y, si llegó observada, cuál la repone (HU06 CA3.2). */
  tipo_origen: 'DIVISION_COMPRA' | 'DIVISION_PARCIAL' | 'FALTANTE' | 'REPOSICION' | null;
  numero_reposicion: number | null;
  acciones: AccionesDeItem;
}

export interface PedidoDetalle extends PedidoResumen {
  version: number;
  cargo_solicitante: string | null;
  registrado_por: string;
  frente_area_nombre: string | null;
  motivo_urgencia: string | null;
  observacion: string | null;
  motivo_anulacion: string | null;
  fecha_anulacion: string | null;
  anulado_por: string | null;
  acciones: { puede_agregar_items: boolean; puede_anular: boolean };
  lecturas: Lectura[];
  items: ItemPedido[];
}

export interface EntradaDeLineaDeTiempo {
  tipo: 'PEDIDO' | 'ITEM' | 'LECTURA';
  fecha_hora: string;
  usuario_nombre: string | null;
  estado: EstadoPedido | EstadoItem | null;
  evento: string | null;
  comentario: string | null;
  item_numero: number | null;
  item_descripcion: string | null;
}

/** Un ítem que se envía: al registrar, al agregar o al corregir. */
export interface ItemNuevo {
  descripcion: string;
  cantidad: string | null;
  unidad_medida: number | null;
  categoria_item: number | null;
  finalidad_uso: string | null;
  marca_preferida: string | null;
  medida_especificacion: string | null;
  equipo_destino: string | null;
  reemplaza_malogrado: boolean;
  perecible: boolean;
  observacion: string | null;
}

/** Lo que se envía a `POST /pedidos/`. `uuid_cliente` lo crea el teléfono y no cambia (RNF06). */
export interface PedidoNuevo {
  uuid_cliente: string;
  tipo: TipoPedido;
  fecha_necesaria: string;
  fecha_hora_dispositivo: string;
  frente_area: number | null;
  motivo_urgencia: string | null;
  observacion: string | null;
  items: ItemNuevo[];
  /** Solo cuando lo registra la oficina a nombre de otro (CU-02.4). */
  canal?: CanalPedido;
  usuario_solicitante?: number;
}

export interface FiltroPedidos {
  buscar: string;
  estado: EstadoPedido | null;
  tipo: TipoPedido | null;
  mios: boolean | null;
}
