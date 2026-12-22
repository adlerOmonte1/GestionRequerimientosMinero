import { ItemAtendido } from '@models/atencion.model';
import { ETIQUETA_TIPO } from '@models/pedido.model';
import { escribirCantidad, TEXTO_SIN_DATO } from '@shared/utils/formatos';
import { escribirDiaNecesario, escribirFechaCorta } from '@shared/utils/presentacion-pedido';
import { FilaPendiente } from './presentacion-bandeja';

/** Cómo se escriben «Mis encargos» (W12), «No enviados» (W13) y los encargos de la W03. */

export interface FilaDeEncargo {
  item: ItemAtendido;
  cantidad: string;
  pedido: string;
  seNecesita: string;
  encargo: string;
  /** Lo que se separa del almacén no se «compra»: no lleva botón. */
  sePuedeComprar: boolean;
  esUrgente: boolean;
}

export interface FilaDeNoEnviado {
  item: ItemAtendido;
  /** 'Clavos de 3" · 3 kilogramo'. */
  titulo: string;
  motivo: string;
  comentario: string;
  /** 'Milagros Vásquez · 13/12 18:50'. */
  decidio: string;
}

function escribirCuanto(item: ItemAtendido): string {
  return `${escribirCantidad(item.cantidad)} ${item.unidad_medida_nombre}`;
}

export function convertirEnEncargo(item: ItemAtendido, hoy: string): FilaDeEncargo {
  const sePuedeComprar = item.estado === 'POR_COMPRAR';
  return {
    item,
    cantidad: escribirCuanto(item),
    pedido: `${item.pedido_codigo} ${ETIQUETA_TIPO[item.tipo]}`,
    seNecesita: escribirDiaNecesario(item.fecha_necesaria, hoy),
    encargo: sePuedeComprar ? 'Por comprar' : 'Por separar',
    sePuedeComprar,
    esUrgente: item.tipo === 'URGENTE',
  };
}

export function convertirEnNoEnviado(item: ItemAtendido): FilaDeNoEnviado {
  const cuando = item.fecha_decision ? escribirFechaCorta(item.fecha_decision) : null;
  return {
    item,
    titulo: `${item.descripcion} · ${escribirCuanto(item)}`,
    motivo: item.motivo_no_envio_nombre ?? TEXTO_SIN_DATO,
    comentario: item.comentario_no_envio ?? '',
    decidio: [item.decidido_por, cuando].filter(Boolean).join(' · '),
  };
}

/** Un encargo en la lista corta del inicio. */
export function convertirEnFilaDelInicio(item: ItemAtendido, hoy: string): FilaPendiente {
  const encargo = convertirEnEncargo(item, hoy);
  return {
    clave: String(item.id),
    codigo: item.pedido_codigo,
    titulo: `${item.descripcion} · ${encargo.cantidad}`,
    detalle: `${item.pedido_codigo} · se necesita ${encargo.seNecesita}`,
    insignia: encargo.encargo,
    tono: 'informativo',
    esUrgente: encargo.esUrgente,
  };
}
