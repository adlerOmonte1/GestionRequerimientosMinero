import { DespachoResumen, LineaDeDespacho } from '@models/despacho.model';
import { TonoInsignia } from '@shared/components/insignia-estado/insignia-estado.component';
import { escribirCantidad } from '@shared/utils/formatos';
import { escribirDiaYMes, escribirFechaCorta, escribirHora } from '@shared/utils/presentacion-pedido';
import { escribirCantidadEnSingularOPlural } from '@shared/utils/textos';

/** Cómo se escriben la tarjeta en camino y lo recibido de la W19. */

export interface TarjetaEnCamino {
  despacho: DespachoResumen;
  titulo: string;
  detalle: string;
  /** 'Abrazadera 1/2" × 6'; de un equipo, solo su nombre. */
  carga: { id: number; texto: string }[];
}

function escribirLineaDeCarga(linea: LineaDeDespacho): string {
  if (linea.tipo === 'EQUIPO') {
    return linea.descripcion;
  }
  return `${linea.descripcion} × ${escribirCantidad(linea.cantidad_enviada)}`;
}

export function convertirEnTarjetaEnCamino(despacho: DespachoResumen): TarjetaEnCamino {
  const dia = escribirDiaYMes(despacho.fecha_hora_salida);
  const hora = escribirHora(despacho.fecha_hora_salida);
  const partes = [despacho.conductor, `salió el ${dia} a las ${hora}`];
  if (despacho.numero_bultos !== null) {
    partes.push(escribirCantidadEnSingularOPlural(despacho.numero_bultos, 'bulto', 'bultos'));
  }
  const pendientes = despacho.lineas.filter((linea) => linea.estado_recepcion === 'PENDIENTE');
  return {
    despacho,
    titulo: `${despacho.codigo} · ${despacho.tipo_vehiculo} ${despacho.placa}`,
    detalle: partes.join(' · '),
    carga: pendientes.map((linea) => ({ id: linea.id, texto: escribirLineaDeCarga(linea) })),
  };
}

export interface FilaRecibida {
  codigo: string;
  titulo: string;
  detalle: string;
  estado: string;
  tono: TonoInsignia;
}

/** 'Guantes de cuero (2 par)': lo que no llegó de una línea. */
function escribirFaltante(linea: LineaDeDespacho): string {
  const falto = Number(linea.cantidad_enviada) - Number(linea.cantidad_recibida ?? 0);
  return `${linea.descripcion} (${falto} ${linea.unidad})`;
}

/** '12 ítems conformes', '1 faltante: Guantes de cuero (2 par)' o '1 con observación: Teflón'. */
function resumirComoLlego(lineas: readonly LineaDeDespacho[]): string {
  const faltantes = lineas.filter((linea) => linea.estado_recepcion === 'FALTANTE');
  const observadas = lineas.filter((linea) => ['DANADO', 'DIFERENTE'].includes(linea.estado_recepcion));
  const partes: string[] = [];
  if (faltantes.length > 0) {
    const cuantos = escribirCantidadEnSingularOPlural(faltantes.length, 'faltante', 'faltantes');
    partes.push(`${cuantos}: ${faltantes.map(escribirFaltante).join(', ')}`);
  }
  if (observadas.length > 0) {
    const nombres = observadas.map((linea) => linea.descripcion).join(', ');
    partes.push(`${observadas.length} con observación: ${nombres}`);
  }
  if (partes.length > 0) {
    return partes.join(' · ');
  }
  return escribirCantidadEnSingularOPlural(lineas.length, 'línea conforme', 'líneas conformes');
}

export function convertirEnFilaRecibida(despacho: DespachoResumen): FilaRecibida {
  const lineas = despacho.lineas;
  const quien = lineas.find((linea) => linea.recibido_por)?.recibido_por;
  const llegada = despacho.fecha_hora_llegada ?? despacho.fecha_hora_salida;
  const cuando = `Recibido el ${escribirFechaCorta(llegada)}`;
  const observado = lineas.some((linea) => linea.estado_recepcion !== 'CONFORME');
  return {
    codigo: despacho.codigo,
    titulo: `${despacho.codigo} · ${despacho.placa}`,
    detalle: `${quien ? `${cuando} por ${quien}` : cuando} · ${resumirComoLlego(lineas)}`,
    estado: observado ? 'Recibido con observación' : 'Recibido',
    tono: observado ? 'aviso' : 'exito',
  };
}
