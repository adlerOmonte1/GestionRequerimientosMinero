import {
  ETIQUETA_ESTADO_ITEM,
  ETIQUETA_ESTADO_PEDIDO,
  ETIQUETA_TIPO,
  EstadoItem,
  EstadoPedido,
  PedidoResumen,
} from '@models/pedido.model';
import { TonoInsignia } from '@shared/components/insignia-estado/insignia-estado.component';
import { ZONA_HORARIA_DE_LIMA } from '@shared/utils/fecha-hora';
import { TEXTO_SIN_DATO } from '@shared/utils/formatos';

/** Cómo se escriben los pedidos: lo usan las pantallas de pedidos y las de la oficina. */

export const TONO_ESTADO_PEDIDO: Readonly<Record<EstadoPedido, TonoInsignia>> = {
  ENVIADO: 'informativo',
  LEIDO: 'informativo',
  EN_ATENCION: 'aviso',
  DESPACHO_PARCIAL: 'aviso',
  DESPACHADO: 'informativo',
  RECIBIDO_CON_PENDIENTES: 'error',
  CERRADO: 'exito',
  ANULADO: 'neutro',
};

export const TONO_ESTADO_ITEM: Readonly<Record<EstadoItem, TonoInsignia>> = {
  REGISTRADO: 'informativo',
  EN_CONSULTA: 'aviso',
  POR_COMPRAR: 'informativo',
  EN_ALMACEN: 'informativo',
  POSTERGADO: 'aviso',
  DESPACHADO: 'informativo',
  RECIBIDO: 'exito',
  RECIBIDO_CON_OBSERVACION: 'aviso',
  FALTANTE: 'error',
  NO_ENVIADO: 'error',
  ANULADO: 'neutro',
};

// 'en-GB' y no 'es-PE': sin el año, el navegador escribe '5/12' en es-PE aunque se pidan dos cifras.
const FORMATO_DIA_Y_MES = new Intl.DateTimeFormat('en-GB', {
  day: '2-digit',
  month: '2-digit',
  timeZone: ZONA_HORARIA_DE_LIMA,
});

const FORMATO_HORA = new Intl.DateTimeFormat('es-PE', {
  hour: '2-digit',
  minute: '2-digit',
  hourCycle: 'h23',
  timeZone: ZONA_HORARIA_DE_LIMA,
});

const FORMATO_DIA_DE_LA_SEMANA = new Intl.DateTimeFormat('es-PE', {
  weekday: 'short',
  timeZone: ZONA_HORARIA_DE_LIMA,
});

/** '2026-12-15T12:12:00Z' → '15/12'. */
export function escribirDiaYMes(instante: string): string {
  return FORMATO_DIA_Y_MES.format(new Date(instante));
}

/** '2026-12-15T12:12:00Z' → '07:12'. */
export function escribirHora(instante: string): string {
  return FORMATO_HORA.format(new Date(instante));
}

/** '2026-12-15T12:12:00Z' → '15/12 07:12'. */
export function escribirFechaCorta(instante: string): string {
  return `${escribirDiaYMes(instante)} ${escribirHora(instante)}`;
}

/** Para cuándo se necesita: 'hoy', o 'mié 16/12'. */
export function escribirDiaNecesario(fecha: string, hoy: string): string {
  if (fecha === hoy) {
    return 'hoy';
  }
  const mediodia = new Date(`${fecha}T12:00:00-05:00`);
  const dia = FORMATO_DIA_DE_LA_SEMANA.format(mediodia).replace('.', '');
  return `${dia} ${FORMATO_DIA_Y_MES.format(mediodia)}`;
}

/** Una fila de la tabla de pedidos (W07). */
export interface FilaPedido {
  codigo: string;
  solicitante: string;
  tipo: string;
  esUrgente: boolean;
  /** El urgente resalta en tinta y sin icono propio (W07). */
  tonoDelTipo: TonoInsignia;
  iconoDelTipo: string | null;
  creado: string;
  seNecesita: string;
  cantidadItems: number;
  lectura: string;
  sinLeer: boolean;
  estado: string;
  tono: TonoInsignia;
}

/** «(llamada)» o «(mensajería)» avisa que lo registró la oficina por otro canal (CU-02.4). */
const SUFIJO_DEL_CANAL = { SISTEMA: '', LLAMADA: ' (llamada)', MENSAJERIA: ' (mensajería)' } as const;

export function convertirEnFila(pedido: PedidoResumen, hoy: string): FilaPedido {
  const sinLeer = pedido.lectura === null && pedido.estado !== 'ANULADO';
  const esUrgente = pedido.tipo === 'URGENTE';
  return {
    codigo: pedido.codigo,
    solicitante: `${pedido.solicitante}${SUFIJO_DEL_CANAL[pedido.canal]}`,
    tipo: ETIQUETA_TIPO[pedido.tipo],
    esUrgente,
    tonoDelTipo: esUrgente ? 'tinta' : 'neutro',
    iconoDelTipo: esUrgente ? null : 'label',
    creado: escribirFechaCorta(pedido.fecha_registro),
    seNecesita: escribirDiaNecesario(pedido.fecha_necesaria, hoy),
    cantidadItems: pedido.cantidad_items,
    lectura: escribirLectura(pedido, sinLeer),
    sinLeer,
    estado: ETIQUETA_ESTADO_PEDIDO[pedido.estado],
    tono: TONO_ESTADO_PEDIDO[pedido.estado],
  };
}

/** 'M. Vásquez · 07:31', 'Sin leer' o '—' si se anuló sin que nadie lo leyera. */
function escribirLectura(pedido: PedidoResumen, sinLeer: boolean): string {
  if (pedido.lectura) {
    return `${pedido.lectura.usuario} · ${escribirHora(pedido.lectura.fecha_hora)}`;
  }
  return sinLeer ? 'Sin leer' : TEXTO_SIN_DATO;
}

/** Cuántos ítems hay en un estado, con el color de ese estado. */
export interface CuentaDeItems {
  texto: string;
  tono: TonoInsignia;
}

/** Los estados que cambian con la cantidad: '1 registrado', '2 registrados'. */
const ESTADO_EN_PLURAL: Readonly<Partial<Record<EstadoItem, string>>> = {
  REGISTRADO: 'registrados',
  POSTERGADO: 'postergados',
  DESPACHADO: 'despachados',
  RECIBIDO: 'recibidos',
  RECIBIDO_CON_OBSERVACION: 'recibidos con observación',
  FALTANTE: 'faltantes',
  NO_ENVIADO: 'no enviados',
  ANULADO: 'anulados',
};

function escribirCuentaDeEstado(estado: EstadoItem, cantidad: number): string {
  const enSingular = ETIQUETA_ESTADO_ITEM[estado].toLocaleLowerCase('es-PE');
  const enPlural = ESTADO_EN_PLURAL[estado] ?? enSingular;
  return cantidad === 1 ? `1 ${enSingular}` : `${cantidad} ${enPlural}`;
}

/** Los ítems agrupados por estado: '1 por comprar', '2 registrados' (W08). */
export function contarItemsPorEstado(estados: readonly EstadoItem[]): CuentaDeItems[] {
  const cuantos = new Map<EstadoItem, number>();
  for (const estado of estados) {
    cuantos.set(estado, (cuantos.get(estado) ?? 0) + 1);
  }
  const cuentas: CuentaDeItems[] = [];
  for (const [estado, cantidad] of cuantos) {
    cuentas.push({
      texto: escribirCuentaDeEstado(estado, cantidad),
      tono: TONO_ESTADO_ITEM[estado],
    });
  }
  return cuentas;
}
