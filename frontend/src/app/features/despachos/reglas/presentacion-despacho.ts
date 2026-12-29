import {
  DespachoDetalle,
  DespachoResumen,
  ETIQUETA_SENTIDO,
  EstadoDespacho,
  LineaDeDespacho,
  SentidoDespacho,
} from '@models/despacho.model';
import { ETIQUETA_ESTADO_ITEM, EstadoItem } from '@models/pedido.model';
import { TonoInsignia } from '@shared/components/insignia-estado/insignia-estado.component';
import { escribirCantidad } from '@shared/utils/formatos';
import {
  TONO_ESTADO_ITEM,
  escribirDiaYMes,
  escribirFechaCorta,
  escribirHora,
} from '@shared/utils/presentacion-pedido';
import { escribirCantidadEnSingularOPlural } from '@shared/utils/textos';

/** Cómo se escriben los despachos en la W15 y la W18. */

const TONO_ESTADO_DESPACHO: Readonly<Record<EstadoDespacho, TonoInsignia>> = {
  EN_TRANSITO: 'tinta',
  RECIBIDO: 'exito',
  ANULADO: 'neutro',
};

const ICONO_ESTADO_DESPACHO: Readonly<Record<EstadoDespacho, string>> = {
  EN_TRANSITO: 'local_shipping',
  RECIBIDO: 'check_circle',
  ANULADO: 'block',
};

export interface InsigniaDeDespacho {
  estado: string;
  tono: TonoInsignia;
  icono: string;
}

export function escribirEstadoDelDespacho(despacho: DespachoResumen): InsigniaDeDespacho {
  return {
    estado: despacho.estado_nombre,
    tono: TONO_ESTADO_DESPACHO[despacho.estado],
    icono: ICONO_ESTADO_DESPACHO[despacho.estado],
  };
}

/** (8, 2) → '8 ítems · 2 equipos'; (0, 0) → 'Viaje sin carga'. */
export function escribirCarga(items: number, equipos: number): string {
  const partes: string[] = [];
  if (items > 0) {
    partes.push(escribirCantidadEnSingularOPlural(items, 'ítem', 'ítems'));
  }
  if (equipos > 0) {
    partes.push(escribirCantidadEnSingularOPlural(equipos, 'equipo', 'equipos'));
  }
  return partes.join(' · ') || 'Viaje sin carga';
}

export interface FilaDeDespacho extends InsigniaDeDespacho {
  codigo: string;
  sentido: string;
  vehiculo: string;
  conductor: string;
  salida: string;
  llegada: string;
  carga: string;
  /** El anulado se sigue leyendo, en gris (W15). */
  anulado: boolean;
}

export function convertirEnFilaDeDespacho(despacho: DespachoResumen): FilaDeDespacho {
  const llegada = despacho.fecha_hora_llegada;
  return {
    ...escribirEstadoDelDespacho(despacho),
    codigo: despacho.codigo,
    sentido: ETIQUETA_SENTIDO[despacho.sentido],
    vehiculo: despacho.placa,
    conductor: despacho.conductor,
    salida: escribirFechaCorta(despacho.fecha_hora_salida),
    llegada: llegada ? escribirFechaCorta(llegada) : '—',
    carga: escribirCarga(despacho.cantidad_items, despacho.cantidad_equipos),
    anulado: despacho.estado === 'ANULADO',
  };
}

export interface FichaDeDespacho {
  etiqueta: string;
  texto: string;
}

export interface ResumenDeDespacho extends InsigniaDeDespacho {
  subtitulo: string;
  /** La banda de arriba; `null` si ya llegó. */
  aviso: string | null;
  fichas: FichaDeDespacho[];
}

/** '4 + 1 equipo', '1 equipo' o 'Viaje sin carga'. */
function escribirItemsYEquipos(despacho: DespachoDetalle): string {
  const { cantidad_items: items, cantidad_equipos: equipos } = despacho;
  if (items > 0 && equipos > 0) {
    return `${items} + ${escribirCantidadEnSingularOPlural(equipos, 'equipo', 'equipos')}`;
  }
  return escribirCarga(items, equipos);
}

function escribirAvisoDelDetalle(despacho: DespachoDetalle): string | null {
  if (despacho.estado === 'ANULADO') {
    const cuando = escribirFechaCorta(despacho.fecha_anulacion ?? despacho.fecha_registro);
    return `Anulado por ${despacho.anulado_por} el ${cuando}: ${despacho.motivo_anulacion}`;
  }
  if (despacho.estado !== 'EN_TRANSITO') {
    return null;
  }
  const dia = escribirDiaYMes(despacho.fecha_hora_salida);
  const hora = escribirHora(despacho.fecha_hora_salida);
  const vehiculo = `${despacho.tipo_vehiculo.toLowerCase()} ${despacho.placa}`;
  const camino = `En camino desde el ${dia} a las ${hora} en el vehículo ${vehiculo} con ${despacho.conductor}.`;
  if (despacho.acciones.includes('recibir')) {
    return `${camino} Confirme la recepción cuando llegue.`;
  }
  return camino;
}

function armarFichas(despacho: DespachoDetalle): FichaDeDespacho[] {
  const llegada = despacho.fecha_hora_llegada;
  const observacion = despacho.motivo_sin_carga
    ? `Sin carga: ${despacho.motivo_sin_carga}`
    : (despacho.observacion ?? '—');
  return [
    { etiqueta: 'Vehículo', texto: `${despacho.placa} · ${despacho.tipo_vehiculo}` },
    { etiqueta: 'Conductor', texto: despacho.conductor },
    { etiqueta: 'Salida', texto: escribirFechaCorta(despacho.fecha_hora_salida) },
    { etiqueta: 'Bultos', texto: String(despacho.numero_bultos ?? '—') },
    { etiqueta: 'Pedidos', texto: despacho.pedidos.join(', ') || '—' },
    { etiqueta: 'Llegada', texto: llegada ? escribirFechaCorta(llegada) : '—' },
    { etiqueta: 'Observación', texto: observacion },
    { etiqueta: 'Ítems', texto: escribirItemsYEquipos(despacho) },
  ];
}

export function resumirDespacho(despacho: DespachoDetalle): ResumenDeDespacho {
  return {
    ...escribirEstadoDelDespacho(despacho),
    subtitulo: `${ETIQUETA_SENTIDO[despacho.sentido]} · registrado por ${despacho.registrado_por}`,
    aviso: escribirAvisoDelDetalle(despacho),
    fichas: armarFichas(despacho),
  };
}

/** '6 unidad', o '12 de 20 unidad' si quedó saldo en almacén (HU05 CA2.3). */
export function escribirCantidadEnviada(linea: LineaDeDespacho): string {
  const enviada = escribirCantidad(linea.cantidad_enviada);
  const disponible = escribirCantidad(linea.cantidad_disponible);
  const cuanto = enviada === disponible ? enviada : `${enviada} de ${disponible}`;
  return `${cuanto} ${linea.unidad}`;
}

/** Qué llegó distinto de lo enviado: 'Llegaron 5 · Llegó doblado'; `null` si nada que decir. */
export function escribirNotaDeRecepcion(linea: LineaDeDespacho): string | null {
  const partes: string[] = [];
  if (linea.cantidad_recibida !== null && linea.estado_recepcion !== 'CONFORME') {
    partes.push(`Llegaron ${escribirCantidad(linea.cantidad_recibida)}`);
  }
  if (linea.comentario_recepcion) {
    partes.push(linea.comentario_recepcion);
  }
  return partes.join(' · ') || null;
}

export interface FilaDeItemEnViaje {
  id: number;
  itemId: number;
  descripcion: string;
  nota: string | null;
  pedido: string;
  cantidad: string;
  estado: string;
  tono: TonoInsignia;
  puedeReponer: boolean;
}

export function convertirEnFilasDeItems(lineas: readonly LineaDeDespacho[]): FilaDeItemEnViaje[] {
  return lineas
    .filter((linea) => linea.tipo === 'ITEM')
    .map((linea) => ({
      id: linea.id,
      itemId: linea.item_id ?? 0,
      descripcion: linea.descripcion,
      nota: escribirNotaDeRecepcion(linea),
      pedido: linea.pedido_codigo ?? '',
      cantidad: escribirCantidadEnviada(linea),
      estado: ETIQUETA_ESTADO_ITEM[linea.estado as EstadoItem],
      tono: TONO_ESTADO_ITEM[linea.estado as EstadoItem],
      puedeReponer: linea.puede_reponer,
    }));
}

export interface FilaDeEquipoEnViaje {
  id: number;
  nombre: string;
  detalle: string;
  orden: string;
  estado: string;
  tono: TonoInsignia;
}

export function convertirEnFilasDeEquipos(
  lineas: readonly LineaDeDespacho[],
  sentido: SentidoDespacho,
): FilaDeEquipoEnViaje[] {
  const motivo = sentido === 'HACIA_MINA' ? 'Regresa reparado' : 'Va a la oficina';
  return lineas
    .filter((linea) => linea.tipo === 'EQUIPO')
    .map((linea) => ({
      id: linea.id,
      nombre: linea.descripcion,
      detalle: `${motivo} · ${linea.orden_codigo}`,
      orden: linea.orden_codigo ?? '',
      estado: linea.estado_nombre,
      tono: linea.estado === 'EN_OPERACION' ? 'exito' : 'informativo',
    }));
}
