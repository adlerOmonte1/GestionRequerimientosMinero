import { ETIQUETA_CANAL, ETIQUETA_ESTADO_PEDIDO, ETIQUETA_TIPO, PedidoDetalle } from '@models/pedido.model';
import { TonoInsignia } from '@shared/components/insignia-estado/insignia-estado.component';
import { TEXTO_SIN_DATO } from '@shared/utils/formatos';
import {
  CuentaDeItems,
  TONO_ESTADO_PEDIDO,
  contarItemsPorEstado,
  escribirDiaNecesario,
  escribirDiaYMes,
  escribirFechaCorta,
  escribirHora,
} from '@shared/utils/presentacion-pedido';

/** La cabecera y el resumen de la W08, ya escritos. */
export interface ResumenDelPedido {
  subtitulo: string;
  esUrgente: boolean;
  tipo: string;
  estado: string;
  tono: TonoInsignia;
  itemsPorEstado: CuentaDeItems[];
  lectura: string;
  seNecesita: string;
  frente: string;
  canal: string;
  /** '3 de 4': los que no están anulados, del total. */
  items: string;
  avisoDeUrgencia: string | null;
  avisoDeAnulacion: string | null;
}

export function resumirPedido(pedido: PedidoDetalle, hoy: string): ResumenDelPedido {
  const vigentes = pedido.items.filter((item) => item.estado !== 'ANULADO');
  return {
    subtitulo: escribirQuienLoPidio(pedido),
    esUrgente: pedido.tipo === 'URGENTE',
    tipo: ETIQUETA_TIPO[pedido.tipo],
    estado: ETIQUETA_ESTADO_PEDIDO[pedido.estado],
    tono: TONO_ESTADO_PEDIDO[pedido.estado],
    itemsPorEstado: contarItemsPorEstado(pedido.items.map((item) => item.estado)),
    lectura: escribirQuienLoLeyo(pedido),
    seNecesita: escribirDiaNecesario(pedido.fecha_necesaria, hoy),
    frente: pedido.frente_area_nombre ?? TEXTO_SIN_DATO,
    canal: ETIQUETA_CANAL[pedido.canal],
    items: `${vigentes.length} de ${pedido.items.length}`,
    avisoDeUrgencia: pedido.motivo_urgencia ? `Urgente: ${pedido.motivo_urgencia}` : null,
    avisoDeAnulacion: escribirAnulacion(pedido),
  };
}

/** 'Solicitado por Pablo Cerafin (Jefe operativo) el 15/12 07:12'. */
function escribirQuienLoPidio(pedido: PedidoDetalle): string {
  const cargo = pedido.cargo_solicitante ? ` (${pedido.cargo_solicitante})` : '';
  const texto = `Solicitado por ${pedido.solicitante}${cargo} el ${escribirFechaCorta(pedido.fecha_registro)}`;
  return pedido.canal === 'SISTEMA' ? texto : `${texto} · registrado por ${pedido.registrado_por}`;
}

function escribirQuienLoLeyo(pedido: PedidoDetalle): string {
  if (!pedido.lectura) {
    return 'La oficina aún no lo ha leído';
  }
  const { nombre, fecha_hora: instante } = pedido.lectura;
  return `Leído por ${nombre} a las ${escribirHora(instante)} del ${escribirDiaYMes(instante)}`;
}

function escribirAnulacion(pedido: PedidoDetalle): string | null {
  if (pedido.estado !== 'ANULADO' || !pedido.fecha_anulacion) {
    return null;
  }
  const cuando = escribirFechaCorta(pedido.fecha_anulacion);
  return `Anulado por ${pedido.anulado_por} el ${cuando}: ${pedido.motivo_anulacion}`;
}
