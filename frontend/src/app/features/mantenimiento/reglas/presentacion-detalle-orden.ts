import {
  AccionDeOrden,
  ETIQUETA_ESTADO_ORDEN,
  ETIQUETA_ETAPA,
  EntradaDeOrden,
  OrdenDetalle,
  OrdenResumen,
  TiemposDeOrden,
} from '@models/mantenimiento.model';
import { TonoInsignia } from '@shared/components/insignia-estado/insignia-estado.component';
import { escribirFechaEnLima, TEXTO_SIN_DATO } from '@shared/utils/formatos';
import { escribirFechaCorta } from '@shared/utils/presentacion-pedido';
import { escribirDuracion, escribirTiempoFuera } from '@shared/utils/duracion';
import { TONO_ESTADO_ORDEN } from './presentacion-orden';

/** La W24, ya escrita: la plantilla no calcula. */

export const ETIQUETA_ACCION: Readonly<Record<AccionDeOrden, string>> = {
  resolver_en_mina: 'Resuelta en la unidad',
  entregar_al_taller: 'Entregar al taller',
  no_requiere_taller: 'No requiere taller',
  recoger_del_taller: 'Recoger del taller',
  dar_de_baja: 'Dar de baja',
};

export interface DatoDeOrden {
  etiqueta: string;
  texto: string;
}

export interface ResumenDeOrden {
  /** 'Generador 5 kW · reportado por Felix Verde el 05/12 18:10'. */
  subtitulo: string;
  estado: string;
  tono: TonoInsignia;
  fichas: DatoDeOrden[];
}

export function resumirOrden(orden: OrdenDetalle): ResumenDeOrden {
  const ingresoAlTaller = orden.historial.find((entrada) => entrada.estado_nuevo === 'EN_TALLER');
  return {
    subtitulo:
      `${orden.equipo_nombre} · reportado por ${orden.reportado_por} ` +
      `el ${escribirFechaCorta(orden.fecha_reporte)}`,
    estado: ETIQUETA_ESTADO_ORDEN[orden.estado],
    tono: TONO_ESTADO_ORDEN[orden.estado],
    fichas: [
      { etiqueta: 'Falla', texto: orden.falla_observada },
      { etiqueta: 'Detiene la operación', texto: orden.detiene_operacion ? 'Sí' : 'No' },
      { etiqueta: 'Taller', texto: orden.taller_nombre ?? TEXTO_SIN_DATO },
      { etiqueta: 'Fuera de operación', texto: escribirDuracion(orden.fuera_de_operacion_segundos) },
      { etiqueta: 'Causa probable', texto: orden.posible_causa ?? TEXTO_SIN_DATO },
      { etiqueta: 'Fecha de la falla', texto: escribirFechaEnLima(orden.fecha_falla, 'fecha') },
      {
        etiqueta: 'Ingresó al taller',
        texto: ingresoAlTaller ? escribirFechaCorta(ingresoAlTaller.fecha_hora) : TEXTO_SIN_DATO,
      },
      { etiqueta: 'Responsable', texto: orden.responsable ?? TEXTO_SIN_DATO },
    ],
  };
}

export interface PasoDeOrden {
  titulo: string;
  fecha: string;
  detalle: string;
}

/** El historial, del cambio más reciente al más antiguo, como la W24. */
export function convertirEnPasosDeOrden(historial: readonly EntradaDeOrden[]): PasoDeOrden[] {
  return [...historial].reverse().map(convertirEnPaso);
}

/** 'Bobinados Huánuco · Fran Soto'; si la etapa no tiene más datos, quién la registró. */
function convertirEnPaso(entrada: EntradaDeOrden): PasoDeOrden {
  const datosDeLaEtapa = [entrada.taller, entrada.responsable, entrada.comentario].filter(Boolean);
  return {
    titulo: ETIQUETA_ESTADO_ORDEN[entrada.estado_nuevo],
    fecha: escribirFechaCorta(entrada.fecha_hora),
    detalle: datosDeLaEtapa.length > 0 ? datosDeLaEtapa.join(' · ') : (entrada.usuario ?? ''),
  };
}

export interface CajaDeEtapa {
  nombre: string;
  duracion: string;
  enCurso: boolean;
}

export function convertirEnCajasDeEtapa(tiempos: TiemposDeOrden): CajaDeEtapa[] {
  return tiempos.etapas.map((etapa) => ({
    nombre: ETIQUETA_ETAPA[etapa.etapa],
    duracion: escribirDuracion(etapa.segundos),
    enCurso: etapa.en_curso,
  }));
}

export interface OrdenAnterior {
  codigo: string;
  /** 'Cambio de carbones · 6 días fuera'. */
  detalle: string;
  estado: string;
  tono: TonoInsignia;
}

/** Las demás órdenes del mismo equipo (CU-07.8 CA8.3). */
export function convertirEnOrdenesAnteriores(
  ordenes: readonly OrdenResumen[],
  codigoActual: string,
): OrdenAnterior[] {
  return ordenes
    .filter((orden) => orden.codigo !== codigoActual)
    .map((orden) => ({
      codigo: orden.codigo,
      detalle: `${orden.falla_observada} · ${escribirTiempoFuera(orden.fuera_de_operacion_segundos)}`,
      estado: ETIQUETA_ESTADO_ORDEN[orden.estado],
      tono: TONO_ESTADO_ORDEN[orden.estado],
    }));
}
