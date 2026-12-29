import { ETIQUETA_SENTIDO, GuiaDeDespacho } from '@models/despacho.model';
import { escribirFechaEnLima, escribirCantidad } from '@shared/utils/formatos';

/** Cómo se escribe la guía de despacho que se imprime (W17, CU-05.3). */

export interface FilaDeGuia {
  numero: string;
  descripcion: string;
  origen: string;
  cantidad: string;
}

export interface HojaDeGuia {
  codigo: string;
  fichas: { etiqueta: string; texto: string }[];
  filas: FilaDeGuia[];
  observaciones: string;
  firmas: string[];
  anulada: boolean;
}

/** Ítems numerados y después los equipos, «E1», con el código de su orden (HU07 CA4.6). */
function armarFilas(guia: GuiaDeDespacho): FilaDeGuia[] {
  const items = guia.items.map((item) => ({
    numero: item.numero,
    descripcion: item.descripcion,
    origen: item.pedido_codigo,
    cantidad: `${escribirCantidad(item.cantidad)} ${item.unidad}`,
  }));
  const equipos = guia.equipos.map((equipo) => ({
    numero: equipo.numero,
    descripcion: `${equipo.nombre} (equipo)`,
    origen: equipo.orden_codigo,
    cantidad: '1',
  }));
  return [...items, ...equipos];
}

function escribirObservaciones(guia: GuiaDeDespacho): string {
  if (guia.motivo_anulacion) {
    return `ANULADO: ${guia.motivo_anulacion}`;
  }
  if (guia.motivo_sin_carga) {
    return `Viaje sin carga: ${guia.motivo_sin_carga}`;
  }
  return guia.observacion ?? '';
}

/** 'PED-2026-00136' → '00136'. */
function acortarCodigo(codigo: string): string {
  return codigo.slice(-5);
}

export function prepararHojaDeGuia(guia: GuiaDeDespacho): HojaDeGuia {
  const haciaLaMina = guia.sentido === 'HACIA_MINA';
  return {
    codigo: guia.codigo,
    fichas: [
      { etiqueta: 'Sentido', texto: ETIQUETA_SENTIDO[guia.sentido] },
      { etiqueta: 'Vehículo', texto: `${guia.placa} · ${guia.tipo_vehiculo}` },
      { etiqueta: 'Conductor', texto: guia.conductor },
      { etiqueta: 'Salida', texto: escribirFechaEnLima(guia.fecha_hora_salida) },
      { etiqueta: 'Bultos', texto: String(guia.numero_bultos ?? '—') },
      { etiqueta: 'Registró', texto: guia.registrado_por },
      { etiqueta: 'Pedidos', texto: guia.pedidos.map(acortarCodigo).join(', ') || '—' },
      { etiqueta: 'Estado', texto: guia.estado_nombre },
    ],
    filas: armarFilas(guia),
    observaciones: escribirObservaciones(guia),
    firmas: [
      haciaLaMina ? 'Entrega (oficina)' : 'Entrega (unidad minera)',
      'Conductor',
      haciaLaMina ? 'Recibe (unidad minera)' : 'Recibe (oficina)',
    ],
    anulada: guia.estado === 'ANULADO',
  };
}
