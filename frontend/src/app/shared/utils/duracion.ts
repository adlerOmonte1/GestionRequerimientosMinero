import { TEXTO_SIN_DATO } from '@shared/utils/formatos';

const SEGUNDOS_POR_MINUTO = 60;
const SEGUNDOS_POR_HORA = 60 * SEGUNDOS_POR_MINUTO;
const SEGUNDOS_POR_DIA = 24 * SEGUNDOS_POR_HORA;

/**
 * Cuánto duró algo, como lo muestran la W22 y la W24. Ejemplos: 1 200 → '20 min'; 10 800 → '3 h';
 * 356 400 → '4 d 3 h'; 691 200 → '8 d'; `null` (la etapa no ocurrió) → '—' (CU-07.7 CA7.3).
 */
export function escribirDuracion(segundos: number | null): string {
  if (segundos === null) {
    return TEXTO_SIN_DATO;
  }
  if (segundos < SEGUNDOS_POR_HORA) {
    return `${Math.floor(segundos / SEGUNDOS_POR_MINUTO)} min`;
  }
  if (segundos < SEGUNDOS_POR_DIA) {
    return `${Math.floor(segundos / SEGUNDOS_POR_HORA)} h`;
  }
  const dias = Math.floor(segundos / SEGUNDOS_POR_DIA);
  const horas = Math.floor((segundos % SEGUNDOS_POR_DIA) / SEGUNDOS_POR_HORA);
  return horas === 0 ? `${dias} d` : `${dias} d ${horas} h`;
}

/** Para las órdenes anteriores de un equipo: 518 400 → '6 días fuera'; 7 200 → '2 h fuera'. */
export function escribirTiempoFuera(segundos: number): string {
  if (segundos < SEGUNDOS_POR_DIA) {
    return `${escribirDuracion(segundos)} fuera`;
  }
  const dias = Math.floor(segundos / SEGUNDOS_POR_DIA);
  return dias === 1 ? '1 día fuera' : `${dias} días fuera`;
}
