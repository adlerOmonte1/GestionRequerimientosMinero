import { Bandeja, ItemPendiente, PedidoSinLeer } from '@models/atencion.model';
import { ETIQUETA_TIPO, TipoPedido } from '@models/pedido.model';
import { TonoInsignia } from '@shared/components/insignia-estado/insignia-estado.component';
import { escribirTiempoTranscurrido } from '@shared/utils/fecha-hora';
import { escribirCantidad } from '@shared/utils/formatos';
import { escribirDiaNecesario } from '@shared/utils/presentacion-pedido';
import { escribirCantidadEnSingularOPlural } from '@shared/utils/textos';

/** Cómo se escriben los pendientes de la oficina (W11) y «Lo más urgente» (W03). */

/** Una fila de una lista de pendientes; lleva al detalle de su pedido. */
export interface FilaPendiente {
  clave: string;
  codigo: string;
  titulo: string;
  detalle: string;
  insignia: string;
  tono: TonoInsignia;
  esUrgente: boolean;
}

export interface GrupoDePendientes {
  titulo: string;
  icono: string;
  filas: FilaPendiente[];
}

/** Las dos columnas de la W11. */
export interface ColumnasDeLaBandeja {
  izquierda: GrupoDePendientes[];
  derecha: GrupoDePendientes[];
}

/** Lo urgente va en tinta; lo demás, neutro. */
function insigniaDelTipo(tipo: TipoPedido): Pick<FilaPendiente, 'insignia' | 'tono' | 'esUrgente'> {
  const esUrgente = tipo === 'URGENTE';
  return { insignia: ETIQUETA_TIPO[tipo], tono: esUrgente ? 'tinta' : 'neutro', esUrgente };
}

function convertirPedidoSinLeer(pedido: PedidoSinLeer, ahora: number): FilaPendiente {
  const cuantos = escribirCantidadEnSingularOPlural(pedido.cantidad_items, 'ítem', 'ítems');
  return {
    clave: pedido.codigo,
    codigo: pedido.codigo,
    titulo: `${pedido.codigo} · ${pedido.solicitante}`,
    detalle: `${cuantos} · enviado ${escribirTiempoTranscurrido(pedido.fecha_registro, ahora)}`,
    ...insigniaDelTipo(pedido.tipo),
  };
}

/** Lo común a toda fila de un ítem: su nombre, su pedido y a dónde lleva. */
function filaDeItem(item: ItemPendiente): Pick<FilaPendiente, 'clave' | 'codigo' | 'titulo' | 'esUrgente'> {
  return {
    clave: String(item.id),
    codigo: item.pedido_codigo,
    titulo: `${item.descripcion} · ${item.pedido_codigo}`,
    esUrgente: item.tipo === 'URGENTE',
  };
}

/** '6 unidad'. */
function escribirCuanto(item: ItemPendiente): string {
  return `${escribirCantidad(item.cantidad)} ${item.unidad_medida_nombre}`;
}

function convertirSinDecision(item: ItemPendiente): FilaPendiente {
  const urgencia = item.tipo === 'URGENTE' ? ' · urgente' : '';
  return {
    ...filaDeItem(item),
    detalle: `${escribirCuanto(item)}${urgencia}`,
    ...insigniaDelTipo(item.tipo),
  };
}

function convertirRespondida(item: ItemPendiente): FilaPendiente {
  const detalle = `${item.consulta?.respondio}: «${item.consulta?.respuesta}»`;
  return { ...filaDeItem(item), detalle, insignia: 'Respondida', tono: 'exito' };
}

function convertirEnConsulta(item: ItemPendiente, ahora: number): FilaPendiente {
  const hace = item.consulta ? escribirTiempoTranscurrido(item.consulta.fecha_pregunta, ahora) : '';
  const detalle = `Preguntado ${hace} por ${item.consulta?.pregunto}`;
  return { ...filaDeItem(item), detalle, insignia: 'En consulta', tono: 'aviso' };
}

function convertirPostergado(item: ItemPendiente, hoy: string): FilaPendiente {
  const prevista = item.fecha_prevista ? escribirDiaNecesario(item.fecha_prevista, hoy) : '';
  const detalle = `${escribirCuanto(item)} · prevista para ${prevista}`;
  return { ...filaDeItem(item), detalle, ...insigniaDelTipo(item.tipo), esUrgente: item.tipo === 'URGENTE' };
}

function convertirFaltante(item: ItemPendiente): FilaPendiente {
  const detalle = `${escribirCuanto(item)} · no llegó`;
  return { ...filaDeItem(item), detalle, insignia: 'Faltante', tono: 'error' };
}

/** '«Pedidos sin leer (2)»' con solo las filas que pide el filtro. */
function armarGrupo(
  nombre: string,
  icono: string,
  filas: FilaPendiente[],
  soloUrgentes: boolean,
): GrupoDePendientes {
  const visibles = soloUrgentes ? filas.filter((fila) => fila.esUrgente) : filas;
  return { titulo: `${nombre} (${visibles.length})`, icono, filas: visibles };
}

/** CU-03.1 CA1.1: cada grupo en su columna, como la W11. El servidor ya los ordena. */
export function armarColumnas(
  bandeja: Bandeja,
  soloUrgentes: boolean,
  ahora: number,
  hoy: string,
): ColumnasDeLaBandeja {
  const sinLeer = bandeja.sin_leer.map((pedido) => convertirPedidoSinLeer(pedido, ahora));
  const respondidas = bandeja.consultas_respondidas.map(convertirRespondida);
  const postergados = bandeja.postergados_vencidos.map((item) => convertirPostergado(item, hoy));
  const sinDecision = bandeja.sin_decision.map(convertirSinDecision);
  const enConsulta = bandeja.en_consulta.map((item) => convertirEnConsulta(item, ahora));
  const faltantes = bandeja.faltantes.map(convertirFaltante);
  return {
    izquierda: [
      armarGrupo('Pedidos sin leer', 'mark_email_unread', sinLeer, soloUrgentes),
      armarGrupo('Consultas respondidas', 'forum', respondidas, soloUrgentes),
      armarGrupo('Postergados cuya fecha llegó', 'event', postergados, soloUrgentes),
    ],
    derecha: [
      armarGrupo('Ítems sin decisión', 'rule', sinDecision, soloUrgentes),
      armarGrupo('En consulta, esperando respuesta', 'help', enConsulta, soloUrgentes),
      armarGrupo('Faltantes por resolver', 'report', faltantes, soloUrgentes),
    ],
  };
}

/** «Lo más urgente» de la W03: lo que espera a la oficina, con lo urgente primero. */
export function elegirLoMasUrgente(bandeja: Bandeja, ahora: number, cuantas: number): FilaPendiente[] {
  const filas = [
    ...bandeja.sin_leer.map((pedido) => convertirPedidoSinLeer(pedido, ahora)),
    ...bandeja.consultas_respondidas.map(convertirRespondida),
    ...bandeja.sin_decision.map(convertirSinDecision),
    ...bandeja.faltantes.map(convertirFaltante),
  ];
  // sort es estable: entre iguales se conserva el orden por antigüedad que manda el servidor
  filas.sort((una, otra) => Number(otra.esUrgente) - Number(una.esUrgente));
  return filas.slice(0, cuantas);
}

/** 'En 2 pedidos': de cuántos pedidos distintos son los ítems. */
export function contarPedidosDe(items: readonly ItemPendiente[]): string {
  const codigos = new Set(items.map((item) => item.pedido_codigo));
  return `En ${escribirCantidadEnSingularOPlural(codigos.size, 'pedido', 'pedidos')}`;
}
