import {
  ETIQUETA_ESTADO_ITEM,
  EntradaDeLineaDeTiempo,
  EstadoItem,
  EstadoPedido,
  ItemPedido,
} from '@models/pedido.model';
import { TEXTO_SIN_DATO } from '@shared/utils/formatos';
import { escribirCantidad } from './formulario-item';
import { escribirDiaYMes, escribirFechaCorta } from './presentacion-pedido';

/** Cómo se escriben un ítem y sus cambios en la W08. */

/** '3.000' y 'metro' → '3 metro'. */
export function escribirCantidadConUnidad(item: ItemPedido): string {
  return `${escribirCantidad(item.cantidad)} ${item.unidad_medida_nombre}`;
}

/** La línea bajo la descripción: medida, marca, uso, equipo y avisos, los que tenga. */
export function escribirDetalleDelItem(item: ItemPedido): string {
  const partes = [
    item.medida_especificacion,
    item.marca_preferida,
    item.finalidad_uso ? `para ${item.finalidad_uso}` : null,
    item.equipo_destino,
    item.reemplaza_malogrado ? 'reemplaza uno malogrado' : null,
    item.perecible ? 'perecible' : null,
    item.observacion,
  ];
  return partes.filter(Boolean).join(' · ');
}

/** La columna «Decisión y detalle»: qué pasó con el ítem y por qué. */
export function escribirDecisionDelItem(item: ItemPedido): string {
  const consulta = item.consultas.find((pregunta) => pregunta.respuesta === null);
  if (item.estado === 'EN_CONSULTA' && consulta) {
    return `Consulta: ${consulta.pregunta}`;
  }
  if (item.estado === 'ANULADO') {
    return `${item.motivo_anulacion} · ${item.anulado_por ?? ''}`;
  }
  if (item.estado === 'NO_ENVIADO') {
    return [item.motivo_no_envio_nombre, item.comentario_no_envio].filter(Boolean).join(' · ');
  }
  if (item.estado === 'POSTERGADO') {
    const hasta = item.fecha_prevista
      ? `para el ${escribirDiaYMes(`${item.fecha_prevista}T12:00:00-05:00`)}`
      : null;
    return [item.motivo_postergacion, hasta].filter(Boolean).join(' · ');
  }
  if (item.descripcion_reemplazo) {
    return `Reemplazo: ${item.descripcion_reemplazo}`;
  }
  return TEXTO_SIN_DATO;
}

/** Un paso de la línea de tiempo. */
export interface PasoDeLineaDeTiempo {
  titulo: string;
  detalle: string;
  fecha: string;
}

const TITULO_DEL_PEDIDO: Partial<Record<EstadoPedido, string>> = {
  ENVIADO: 'Pedido enviado',
  CERRADO: 'Pedido cerrado',
  ANULADO: 'Pedido anulado',
};

/** Cambios que no mueven el estado: se nombran por lo que se hizo. */
const TITULO_DEL_CAMBIO: Readonly<Record<string, string>> = {
  editar: 'Corregido',
  agregar: 'Agregado',
};

export function convertirEnPaso(entrada: EntradaDeLineaDeTiempo): PasoDeLineaDeTiempo {
  const detalle = [entrada.comentario, entrada.usuario_nombre].filter(Boolean).join(' · ');
  return { titulo: escribirTitulo(entrada), detalle, fecha: escribirFechaCorta(entrada.fecha_hora) };
}

/** '2 · Llave Stilson 18" → En consulta', 'Lectura registrada' o 'Pedido enviado'. */
function escribirTitulo(entrada: EntradaDeLineaDeTiempo): string {
  if (entrada.tipo === 'LECTURA') {
    return 'Lectura registrada';
  }
  if (entrada.tipo === 'PEDIDO') {
    return TITULO_DEL_PEDIDO[entrada.estado as EstadoPedido] ?? '';
  }
  const item = `${entrada.item_numero} · ${entrada.item_descripcion}`;
  const cambio = TITULO_DEL_CAMBIO[entrada.evento ?? ''];
  if (cambio) {
    return `${item} · ${cambio}`;
  }
  return `${item} → ${ETIQUETA_ESTADO_ITEM[entrada.estado as EstadoItem]}`;
}
