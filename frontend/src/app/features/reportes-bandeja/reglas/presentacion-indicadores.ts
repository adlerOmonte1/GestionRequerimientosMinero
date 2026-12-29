/**
 * Cómo se escriben los indicadores I1 a I7 en la W04 y la W27 (CU-10.2). Los nombres y las fórmulas
 * son los del D02 §12.
 */
import { ETIQUETA_ETAPA } from '@models/mantenimiento.model';
import { ETIQUETA_TIPO, EstadoPedido } from '@models/pedido.model';
import {
  CodigoIndicador,
  Indicador,
  PedidosPorEstado,
  PedidosPorTipo,
  TiempoPorEtapa,
} from '@models/reporte.model';
import { escribirDuracion } from '@shared/utils/duracion';

export const TEXTO_SIN_DATOS = 'Sin datos';

const SEGUNDOS_POR_DIA = 86400;

const APARIENCIA: Readonly<Record<CodigoIndicador, { nombre: string; icono: string }>> = {
  I1: { nombre: 'Tiempo de lectura', icono: 'visibility' },
  I2: { nombre: 'Tiempo de atención', icono: 'local_shipping' },
  I3: { nombre: 'Decisión oportuna', icono: 'rule' },
  I4: { nombre: 'Ítems conformes', icono: 'task_alt' },
  I5: { nombre: 'Faltantes', icono: 'report' },
  I6: { nombre: 'Recepción confirmada', icono: 'inventory' },
  I7: { nombre: 'Tiempo en mantenimiento', icono: 'build' },
};

/** Las filas de «Pedidos por estado» del D05: «En atención» suma los leídos. */
const BARRAS_DE_ESTADO: readonly { etiqueta: string; estados: readonly EstadoPedido[] }[] = [
  { etiqueta: 'Enviado, sin leer', estados: ['ENVIADO'] },
  { etiqueta: 'En atención', estados: ['LEIDO', 'EN_ATENCION'] },
  { etiqueta: 'Despacho parcial', estados: ['DESPACHO_PARCIAL'] },
  { etiqueta: 'Despachado', estados: ['DESPACHADO'] },
  { etiqueta: 'Recibido con pendientes', estados: ['RECIBIDO_CON_PENDIENTES'] },
  { etiqueta: 'Cerrado', estados: ['CERRADO'] },
  { etiqueta: 'Anulado', estados: ['ANULADO'] },
];

export interface TarjetaDeIndicador {
  /** 'total' es «Pedidos del periodo», que no es un indicador del D02. */
  codigo: CodigoIndicador | 'total';
  titulo: string;
  icono: string;
  cifra: string;
  nota: string;
}

export interface Barra {
  etiqueta: string;
  cifra: string;
  /** El largo de la barra respecto de la mayor, de 0 a 100. */
  largo: number;
}

export interface FilaPorTipo {
  tipo: string;
  pedidos: number;
  lectura: string;
  atencion: string;
  faltantes: string;
}

/** 86.4 → '86 %'; null → 'Sin datos'. */
export function escribirPorcentaje(porcentaje: number | null): string {
  if (porcentaje === null) {
    return TEXTO_SIN_DATOS;
  }
  return `${Math.round(porcentaje)} %`;
}

/** 1080 → '18 min'; null → 'Sin datos' (CA2.2). */
export function escribirTiempo(segundos: number | null): string {
  if (segundos === null) {
    return TEXTO_SIN_DATOS;
  }
  return escribirDuracion(segundos);
}

/** La nota bajo la cifra, con las palabras del D05: '6 de 7 dentro del plazo'. */
function escribirNota(indicador: Indicador): string {
  const casos = `${indicador.numerador} de ${indicador.denominador}`;
  const notas: Record<CodigoIndicador, string> = {
    I1: 'Envío a primera lectura',
    I2: 'Envío a despacho',
    I3: `${casos} dentro del plazo`,
    I4: `${casos} ítems recibidos sin observación`,
    I5: `${casos} ítems despachados`,
    I6: `${casos} despachos`,
    I7: 'Promedio por orden',
  };
  return notas[indicador.codigo];
}

export function convertirEnTarjeta(indicador: Indicador): TarjetaDeIndicador {
  const esTiempo = indicador.unidad === 'duracion';
  const cifra = esTiempo ? escribirTiempo(indicador.valor) : escribirPorcentaje(indicador.valor);
  return {
    codigo: indicador.codigo,
    titulo: `${indicador.codigo} · ${APARIENCIA[indicador.codigo].nombre}`,
    icono: APARIENCIA[indicador.codigo].icono,
    cifra,
    nota: escribirNota(indicador),
  };
}

/** (3, 12) → 25; sin un máximo, la barra queda vacía. */
function calcularLargo(cantidad: number, mayor: number): number {
  if (mayor === 0) {
    return 0;
  }
  return (cantidad / mayor) * 100;
}

export function armarBarrasDeEstado(porEstado: readonly PedidosPorEstado[]): Barra[] {
  const cantidades: number[] = [];
  for (const barra of BARRAS_DE_ESTADO) {
    let cantidad = 0;
    for (const fila of porEstado) {
      if (barra.estados.includes(fila.estado)) {
        cantidad += fila.cantidad;
      }
    }
    cantidades.push(cantidad);
  }
  const mayor = Math.max(...cantidades);
  return BARRAS_DE_ESTADO.map((barra, posicion) => ({
    etiqueta: barra.etiqueta,
    cifra: String(cantidades[posicion]),
    largo: calcularLargo(cantidades[posicion], mayor),
  }));
}

/** 216 000 s → '2.5 d', como «I7 por etapa» de la W27. */
function escribirEnDias(segundos: number | null): string {
  if (segundos === null) {
    return TEXTO_SIN_DATOS;
  }
  const dias = segundos / SEGUNDOS_POR_DIA;
  return `${dias.toFixed(1)} d`;
}

export function armarBarrasDeEtapa(porEtapa: readonly TiempoPorEtapa[]): Barra[] {
  const mayor = Math.max(0, ...porEtapa.map((tiempo) => tiempo.duracion ?? 0));
  return porEtapa.map((tiempo) => ({
    etiqueta: ETIQUETA_ETAPA[tiempo.etapa],
    cifra: escribirEnDias(tiempo.duracion),
    largo: calcularLargo(tiempo.duracion ?? 0, mayor),
  }));
}

export function convertirEnFilaPorTipo(fila: PedidosPorTipo): FilaPorTipo {
  return {
    tipo: ETIQUETA_TIPO[fila.tipo],
    pedidos: fila.pedidos,
    lectura: escribirTiempo(fila.lectura),
    atencion: escribirTiempo(fila.atencion),
    faltantes: escribirPorcentaje(fila.faltantes),
  };
}
