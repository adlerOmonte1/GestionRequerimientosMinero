/** El periodo de la W27: «7 días / 30 días / Todo», o un rango escrito (CU-10.1 CA1.1). */
import { Periodo } from '@models/reporte.model';
import { sumarDias } from '@shared/utils/fecha-hora';

export type AtajoDePeriodo = '7' | '30' | 'todo';
/** 'rango' es el que escribe el Administrador en «Desde» y «Hasta». */
export type OpcionDePeriodo = AtajoDePeriodo | 'rango';

export const OPCIONES_DE_PERIODO: readonly { opcion: OpcionDePeriodo; texto: string }[] = [
  { opcion: '7', texto: '7 días' },
  { opcion: '30', texto: '30 días' },
  { opcion: 'todo', texto: 'Todo' },
];

export const MENSAJE_RANGO_AL_REVES = 'La fecha de inicio es posterior a la fecha final.';

const DIAS_DEL_ATAJO: Readonly<Record<'7' | '30', number>> = { '7': 7, '30': 30 };

/** ('7', '2026-12-22') → { desde: '2026-12-16', hasta: '2026-12-22' }: hoy cuenta como un día. */
export function calcularPeriodo(atajo: AtajoDePeriodo, hoy: string): Periodo {
  if (atajo === 'todo') {
    return { desde: '', hasta: '' };
  }
  const diasAntes = DIAS_DEL_ATAJO[atajo] - 1;
  return { desde: sumarDias(hoy, -diasAntes), hasta: hoy };
}

/** CA1.3: con las dos fechas escritas, el inicio no puede ser posterior al fin. */
export function estaAlReves(periodo: Periodo): boolean {
  if (periodo.desde === '' || periodo.hasta === '') {
    return false;
  }
  return periodo.desde > periodo.hasta;
}

/** La nota de «Pedidos del periodo»: '30 días', 'Todo el registro' o 'En el rango elegido'. */
export function describirPeriodo(opcion: OpcionDePeriodo): string {
  if (opcion === 'todo') {
    return 'Todo el registro';
  }
  if (opcion === 'rango') {
    return 'En el rango elegido';
  }
  return `${opcion} días`;
}
