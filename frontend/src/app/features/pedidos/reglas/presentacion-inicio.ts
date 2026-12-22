import { BorradorDePedido } from '@offline/borrador.model';
import {
  ConsultaPendiente,
  ETIQUETA_ESTADO_PEDIDO,
  ETIQUETA_TIPO,
  EstadoPedido,
  PedidoResumen,
} from '@models/pedido.model';
import { TonoInsignia } from '@shared/components/insignia-estado/insignia-estado.component';
import { escribirCantidadEnSingularOPlural } from '@shared/utils/textos';
import { TONO_ESTADO_PEDIDO, escribirDiaNecesario, escribirHora } from './presentacion-pedido';

/** El inicio de la unidad minera (W02 y W32). */

/** 'Buenos días' hasta el mediodía, 'Buenas tardes' hasta las 19:00 y 'Buenas noches' después. */
export function elegirSaludo(horaDeLima: string): string {
  const hora = Number(horaDeLima.slice(0, 2));
  if (hora < 12) {
    return 'Buenos días';
  }
  return hora < 19 ? 'Buenas tardes' : 'Buenas noches';
}

/** El aviso de borradores pendientes, o `null` si no hay ninguno. */
export function avisarDeBorradores(borradores: readonly BorradorDePedido[]): string | null {
  if (borradores.length === 0) {
    return null;
  }
  const cuantos = escribirCantidadEnSingularOPlural(
    borradores.length,
    'pedido guardado como borrador',
    'pedidos guardados como borrador',
  );
  const salenSolos = borradores.some((borrador) => borrador.enviar_al_volver_la_senal);
  const queHaran = salenSolos ? ' Se enviarán solos cuando vuelva la conexión.' : '';
  return `Tiene ${cuantos} en este teléfono.${queHaran}`;
}

/** Una pregunta sin responder, con el pedido del que es. */
export interface PreguntaPendiente {
  codigo: string;
  titulo: string;
  consulta: ConsultaPendiente;
}

export function reunirPreguntas(pedidos: readonly PedidoResumen[]): PreguntaPendiente[] {
  const preguntas: PreguntaPendiente[] = [];
  for (const pedido of pedidos) {
    for (const consulta of pedido.consultas_pendientes) {
      const titulo = `${consulta.item_descripcion} · ${pedido.codigo}`;
      preguntas.push({ codigo: pedido.codigo, titulo, consulta });
    }
  }
  return preguntas;
}

/** Una fila de «Pedidos recientes». */
export interface PedidoReciente {
  codigo: string;
  titulo: string;
  detalle: string;
  estado: string;
  tono: TonoInsignia;
  esUrgente: boolean;
}

export function convertirEnReciente(pedido: PedidoResumen, hoy: string): PedidoReciente {
  const cuantos = escribirCantidadEnSingularOPlural(pedido.cantidad_items, 'ítem', 'ítems');
  return {
    codigo: pedido.codigo,
    titulo: `${pedido.codigo} · ${ETIQUETA_TIPO[pedido.tipo]}`,
    detalle: `${cuantos} · se necesita ${escribirDiaNecesario(pedido.fecha_necesaria, hoy)} · ${pedido.resumen_items}`,
    estado: ETIQUETA_ESTADO_PEDIDO[pedido.estado],
    tono: TONO_ESTADO_PEDIDO[pedido.estado],
    esUrgente: pedido.tipo === 'URGENTE',
  };
}

/** Un paso de «Cómo va su último pedido». */
export interface PasoDelPedido {
  texto: string;
  cumplido: boolean;
}

const PASOS = ['Enviado', 'Leído por la oficina', 'Decisión por ítem', 'Despachado', 'Recibido'];

/** Cuántos pasos se cumplieron en cada estado del pedido. Un pedido anulado no tiene pasos. */
const PASOS_CUMPLIDOS: Readonly<Record<EstadoPedido, number>> = {
  ENVIADO: 1,
  LEIDO: 2,
  EN_ATENCION: 3,
  DESPACHO_PARCIAL: 3,
  DESPACHADO: 4,
  RECIBIDO_CON_PENDIENTES: 4,
  CERRADO: 5,
  ANULADO: 0,
};

export function seguirElPedido(pedido: PedidoResumen): PasoDelPedido[] {
  const pasos: PasoDelPedido[] = [];
  for (const [posicion, nombre] of PASOS.entries()) {
    const texto = posicion === 0 ? `${nombre} ${escribirHora(pedido.fecha_registro)}` : nombre;
    pasos.push({ texto, cumplido: posicion < PASOS_CUMPLIDOS[pedido.estado] });
  }
  return pasos;
}
