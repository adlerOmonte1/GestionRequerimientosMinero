import {
  ETIQUETA_ESTADO_ORDEN,
  ETIQUETA_ETAPA,
  EstadoOrden,
  EtapaDeOrden,
  OrdenResumen,
  UbicacionDeEquipo,
} from '@models/mantenimiento.model';
import { TonoInsignia } from '@shared/components/insignia-estado/insignia-estado.component';
import { escribirFechaCorta } from '@shared/utils/presentacion-pedido';
import { escribirDuracion } from '@shared/utils/duracion';

/** Cómo se escriben las órdenes en la W22 y en la cabecera de la W24. */

export const TONO_ESTADO_ORDEN: Readonly<Record<EstadoOrden, TonoInsignia>> = {
  REPORTADO: 'aviso',
  EN_TRASLADO_A_OFICINA: 'informativo',
  EN_OFICINA: 'informativo',
  EN_TALLER: 'aviso',
  EN_ALMACEN: 'informativo',
  EN_TRASLADO_A_MINA: 'informativo',
  EN_OPERACION: 'exito',
  DADO_DE_BAJA: 'neutro',
};

/** En qué estado está la orden mientras el equipo pasa por cada etapa. */
export const ESTADO_DE_LA_ETAPA: Readonly<Record<EtapaDeOrden, EstadoOrden>> = {
  ESPERA_EN_MINA: 'REPORTADO',
  TRASLADO_A_OFICINA: 'EN_TRASLADO_A_OFICINA',
  ESPERA_EN_OFICINA: 'EN_OFICINA',
  TALLER: 'EN_TALLER',
  ALMACEN: 'EN_ALMACEN',
  TRASLADO_A_MINA: 'EN_TRASLADO_A_MINA',
};

export interface FilaDeOrden {
  codigo: string;
  equipo: string;
  falla: string;
  /** '16/12 06:20'. */
  reportado: string;
  detiene: 'Sí' | 'No';
  tonoDeDetiene: TonoInsignia;
  /** Las que detienen la operación y siguen abiertas llevan la barra a la izquierda (CA1.4). */
  esPrioritaria: boolean;
  fueraDeOperacion: string;
  estado: string;
  tono: TonoInsignia;
}

export function convertirEnFilaDeOrden(orden: OrdenResumen): FilaDeOrden {
  return {
    codigo: orden.codigo,
    equipo: orden.equipo_nombre,
    falla: orden.falla_observada,
    reportado: escribirFechaCorta(orden.fecha_reporte),
    detiene: orden.detiene_operacion ? 'Sí' : 'No',
    tonoDeDetiene: orden.detiene_operacion ? 'tinta' : 'neutro',
    esPrioritaria: orden.detiene_operacion && orden.fecha_cierre === null,
    fueraDeOperacion: escribirDuracion(orden.fuera_de_operacion_segundos),
    estado: ETIQUETA_ESTADO_ORDEN[orden.estado],
    tono: TONO_ESTADO_ORDEN[orden.estado],
  };
}

export interface TarjetaDeEtapa {
  estado: EstadoOrden;
  nombre: string;
  cantidad: number;
}

/**
 * Las seis tarjetas de la W22, con cuántas órdenes abiertas hay en cada etapa. Ejemplo: dos órdenes
 * EN_TALLER y el resto vacío → la tarjeta «Taller» con 2 y las demás con 0.
 */
export function contarPorEtapa(
  ubicaciones: readonly UbicacionDeEquipo[],
  tipoDeEquipo: number | null,
): TarjetaDeEtapa[] {
  const delTipo = ubicaciones.filter((fila) => tipoDeEquipo === null || fila.tipo_equipo === tipoDeEquipo);
  const etapas = Object.keys(ETIQUETA_ETAPA) as EtapaDeOrden[];
  return etapas.map((etapa) => {
    const estado = ESTADO_DE_LA_ETAPA[etapa];
    const cantidad = delTipo.filter((fila) => fila.estado === estado).length;
    return { estado, nombre: ETIQUETA_ETAPA[etapa], cantidad };
  });
}
