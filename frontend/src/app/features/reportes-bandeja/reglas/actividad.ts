/** «Actividad reciente» de la W04: los últimos registros de la auditoría, en lenguaje del proceso. */
import { ETIQUETA_ACCION, Evento } from '@models/evento.model';
import { sumarDias, obtenerFechaDeHoyEnLima } from '@shared/utils/fecha-hora';
import { escribirFechaEnLima } from '@shared/utils/formatos';
import { escribirAutor, escribirEntidad, escribirReferencia } from './auditoria';

/** Lo que cada operación significa en el proceso; las demás se nombran por acción y entidad. */
const TITULOS: Readonly<Record<string, string>> = {
  'CREAR:pedido': 'Pedido enviado',
  'CREAR:despacho': 'Despacho registrado',
  'CREAR:orden_mantenimiento': 'Falla reportada',
  'CAMBIAR_ESTADO:pedido_item': 'Ítem actualizado',
  'CAMBIAR_ESTADO:despacho': 'Despacho actualizado',
  'CAMBIAR_ESTADO:orden_mantenimiento': 'Orden de mantenimiento actualizada',
};

/** Los ingresos al sistema no son actividad del proceso: se ven en la auditoría. */
const ACCIONES_DE_SESION: readonly string[] = ['INICIAR_SESION', 'SESION_FALLIDA'];

export interface Actividad {
  id: number;
  titulo: string;
  detalle: string;
  momento: string;
}

/** Hoy → '07:58'; ayer → 'ayer'; antes → '13/12'. */
export function escribirMomento(fechaHora: string, ahoraEnMilisegundos: number): string {
  const hoy = obtenerFechaDeHoyEnLima(ahoraEnMilisegundos);
  const dia = obtenerFechaDeHoyEnLima(Date.parse(fechaHora));
  if (dia === hoy) {
    return escribirFechaEnLima(fechaHora, 'hora');
  }
  if (dia === sumarDias(hoy, -1)) {
    return 'ayer';
  }
  return escribirFechaEnLima(fechaHora, 'fecha').slice(0, 5);
}

function convertirEnActividad(evento: Evento, ahoraEnMilisegundos: number): Actividad {
  const porDefecto = `${ETIQUETA_ACCION[evento.accion]} · ${escribirEntidad(evento.entidad)}`;
  return {
    id: evento.id,
    titulo: TITULOS[`${evento.accion}:${evento.entidad}`] ?? porDefecto,
    detalle: `${escribirAutor(evento)} · ${escribirReferencia(evento)}`,
    momento: escribirMomento(evento.fecha_hora, ahoraEnMilisegundos),
  };
}

export function elegirActividadReciente(
  eventos: readonly Evento[],
  ahoraEnMilisegundos: number,
  cuantas: number,
): Actividad[] {
  const delProceso = eventos.filter((evento) => !ACCIONES_DE_SESION.includes(evento.accion));
  return delProceso.slice(0, cuantas).map((evento) => convertirEnActividad(evento, ahoraEnMilisegundos));
}
