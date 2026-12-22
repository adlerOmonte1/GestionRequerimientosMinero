// Formatos para mostrar fechas. El pipe `fechaLima` (para la vista) y cualquier TypeScript que arme un
// texto usan estas mismas funciones, así una fecha se ve igual en todas las pantallas (CG7).

import { DESFASE_DE_LIMA, ZONA_HORARIA_DE_LIMA } from './fecha-hora';

/** Lo que se muestra cuando falta el dato o no se puede leer. */
export const TEXTO_SIN_DATO = '—';

/** Cómo se muestra una fecha: solo el día, día y hora, o solo la hora. */
export type FormatoFecha = 'fecha' | 'fechaHora' | 'hora';

// Un formato por cada forma de mostrar una fecha, siempre con la hora de Lima.
const FORMATOS_DE_FECHA: Readonly<Record<FormatoFecha, Intl.DateTimeFormat>> = {
  fecha: new Intl.DateTimeFormat('es-PE', {
    timeZone: ZONA_HORARIA_DE_LIMA,
    day: '2-digit',
    month: '2-digit',
    year: 'numeric',
  }),
  fechaHora: new Intl.DateTimeFormat('es-PE', {
    timeZone: ZONA_HORARIA_DE_LIMA,
    day: '2-digit',
    month: '2-digit',
    year: 'numeric',
    hour: '2-digit',
    minute: '2-digit',
    hour12: false,
  }),
  hora: new Intl.DateTimeFormat('es-PE', {
    timeZone: ZONA_HORARIA_DE_LIMA,
    hour: '2-digit',
    minute: '2-digit',
    hour12: false,
  }),
};

// Una fecha sola, sin hora: '2026-12-12'.
const ES_SOLO_UNA_FECHA = /^\d{4}-\d{2}-\d{2}$/;

/**
 * Fecha para mostrar, con la hora de Lima y no con la del teléfono.
 *
 * Ejemplos:
 *   ('2026-12-12T15:30:00Z') → '12/12/2026 10:30'
 *   ('2026-12-12T15:30:00Z', 'hora') → '10:30'
 *   ('2026-12-12', 'fecha') → '12/12/2026' (una fecha sola no se corre de día por la zona horaria)
 *   (null) → '—'
 */
export function escribirFechaEnLima(
  valor: string | null | undefined,
  formato: FormatoFecha = 'fechaHora',
): string {
  if (!valor) {
    return TEXTO_SIN_DATO;
  }
  let instante = valor;
  if (ES_SOLO_UNA_FECHA.test(valor)) {
    // Una fecha sola se lee al mediodía de Lima: ninguna zona horaria la pasa al día anterior.
    instante = `${valor}T12:00:00${DESFASE_DE_LIMA}`; // '2026-12-12T12:00:00-05:00'
  }
  const fecha = new Date(instante);
  if (Number.isNaN(fecha.getTime())) {
    return TEXTO_SIN_DATO;
  }
  const texto = FORMATOS_DE_FECHA[formato].format(fecha); // '12/12/2026, 10:30'
  return texto.replace(',', ''); // '12/12/2026 10:30'
}

/** La API manda tres decimales: '3.000' → '3', '2.500' → '2.5'. */
export function escribirCantidad(cantidad: string): string {
  return String(Number(cantidad));
}
