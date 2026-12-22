// Datos de ejemplo de la atención en la oficina (CU-03.1 a CU-04.6) para las pruebas.
import { Bandeja, ItemAtendido, ItemConSuPedido, ItemPendiente } from '@models/atencion.model';

/** Un ítem urgente sin decidir, como lo manda la bandeja. */
export function crearItemPendiente(cambios: Partial<ItemPendiente> = {}): ItemPendiente {
  return { ...crearItemConSuPedido(), consulta: null, ...cambios };
}

/** Un encargo por comprar. */
export function crearItemAtendido(cambios: Partial<ItemAtendido> = {}): ItemAtendido {
  return {
    ...crearItemConSuPedido(),
    estado: 'POR_COMPRAR',
    motivo_no_envio_nombre: null,
    comentario_no_envio: null,
    fecha_hora_compra: null,
    proveedor: null,
    decidido_por: null,
    fecha_decision: null,
    responsables: ['Luis Huamán'],
    ...cambios,
  };
}

/** Un pedido sin leer y dos ítems sin decidir: uno urgente y uno regular. */
export function crearBandeja(cambios: Partial<Bandeja> = {}): Bandeja {
  return {
    sin_leer: [
      {
        codigo: 'PED-2026-00042',
        tipo: 'REGULAR',
        solicitante: 'Felix Verde',
        fecha_registro: '2026-12-15T07:26:00-05:00',
        cantidad_items: 3,
      },
    ],
    sin_decision: [
      crearItemPendiente(),
      crearItemPendiente({ id: 22, pedido_codigo: 'PED-2026-00040', tipo: 'REGULAR' }),
    ],
    consultas_respondidas: [],
    en_consulta: [],
    postergados_vencidos: [],
    faltantes: [],
    ...cambios,
  };
}

function crearItemConSuPedido(): ItemConSuPedido {
  return {
    id: 21,
    version: 3,
    descripcion: 'Manguera hidráulica',
    cantidad: '3.000',
    unidad_medida_nombre: 'metro',
    finalidad_uso: null,
    estado: 'REGISTRADO',
    pedido_codigo: 'PED-2026-00041',
    tipo: 'URGENTE',
    solicitante: 'Felix Verde',
    fecha_registro: '2026-12-15T07:12:00-05:00',
    fecha_necesaria: '2026-12-15',
    fecha_prevista: null,
  };
}
