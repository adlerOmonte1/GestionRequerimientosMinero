import { BorradorDePedido } from '@offline/borrador.model';
import { ETIQUETA_TIPO } from '@models/pedido.model';
import { escribirCantidadEnSingularOPlural } from '@shared/utils/textos';
import { escribirDiaYMes, escribirFechaCorta } from '@shared/utils/presentacion-pedido';

/** Cómo se escribe un borrador en la W06. */
export interface FilaBorrador {
  borrador: BorradorDePedido;
  /** 'Urgente · 2 ítems · se necesita el 15/12'. */
  titulo: string;
  /** 'Guardado el 15/12 08:14 · Manguera, Teflón'. */
  detalle: string;
  situacion: string;
  rechazado: boolean;
}

export function convertirEnFilaDeBorrador(borrador: BorradorDePedido): FilaBorrador {
  const { pedido } = borrador;
  const cuantos = escribirCantidadEnSingularOPlural(pedido.items.length, 'ítem', 'ítems');
  const paraCuando = escribirDiaYMes(`${pedido.fecha_necesaria}T12:00:00-05:00`);
  const descripciones = pedido.items.map((item) => item.descripcion || 'sin descripción');
  return {
    borrador,
    titulo: `${ETIQUETA_TIPO[pedido.tipo]} · ${cuantos} · se necesita el ${paraCuando}`,
    detalle: `Guardado el ${escribirFechaCorta(borrador.guardado_en)} · ${descripciones.join(', ')}`,
    situacion: escribirSituacion(borrador),
    rechazado: borrador.error !== null,
  };
}

/** Si saldrá solo, si espera al usuario o por qué lo rechazó el servidor. */
function escribirSituacion(borrador: BorradorDePedido): string {
  if (borrador.error !== null) {
    return `No se envió: ${borrador.error}. Edítelo para corregirlo.`;
  }
  return borrador.enviar_al_volver_la_senal
    ? 'Se enviará solo al volver la señal'
    : 'Guardado para seguirlo después';
}
