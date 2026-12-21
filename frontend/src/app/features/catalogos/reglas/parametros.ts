/**
 * Los plazos de alerta de la W31 (D05 §7.31, RF43). El servidor guarda los dos en minutos; la W31
 * muestra el urgente en minutos y el regular en horas, como el prototipo.
 */
export type UnidadDelPlazo = 'minutos' | 'horas';

export interface PlazoDeAlerta {
  clave: string;
  etiqueta: string;
  unidad: UnidadDelPlazo;
  ayuda: string;
}

export const PLAZOS_DE_ALERTA: readonly PlazoDeAlerta[] = [
  {
    clave: 'plazo_alerta_urgente_min',
    etiqueta: 'Pedido urgente sin leer',
    unidad: 'minutos',
    ayuda: 'Se avisa a toda la oficina al vencer el plazo',
  },
  {
    clave: 'plazo_alerta_regular_min',
    etiqueta: 'Pedido regular sin leer',
    unidad: 'horas',
    ayuda: 'Se muestra la alerta en la bandeja',
  },
];

const MINUTOS_POR_HORA = 60;

/**
 * El plazo guardado, escrito en la unidad de la pantalla.
 * Ejemplos: ('180', 'horas') → '3'; ('90', 'horas') → '1.5'; ('30', 'minutos') → '30'.
 */
export function escribirPlazoEnSuUnidad(minutosGuardados: string, unidad: UnidadDelPlazo): string {
  if (unidad === 'minutos') {
    return minutosGuardados;
  }
  const horas = Number(minutosGuardados) / MINUTOS_POR_HORA;
  return String(Math.round(horas * 100) / 100);
}

/**
 * Lo que escribió el Administrador, en minutos enteros para el servidor.
 * Ejemplos: ('3', 'horas') → '180'; ('1,5', 'horas') → '90'; ('45', 'minutos') → '45'.
 */
export function convertirPlazoAMinutos(plazoEscrito: string, unidad: UnidadDelPlazo): string {
  const numeroEscrito = plazoEscrito.trim().replace(',', '.');
  if (unidad === 'minutos') {
    return numeroEscrito;
  }
  const minutos = Number(numeroEscrito) * MINUTOS_POR_HORA;
  return String(Math.round(minutos));
}
