// PENDIENTE (P-01): este número debe venir de los parámetros del sistema (módulo 2); hoy es el del servidor.
export const INTENTOS_MAXIMOS = 5;
const DESDE_EL_FALLO = 3; // D05 §7.1: se informan los intentos restantes desde el tercer fallo

/**
 * Agrega al mensaje del servidor cuántos intentos quedan (D05 §7.1, W01).
 * Ejemplo: ('Usuario o contraseña incorrectos.', 3) → '… Le quedan 2 intentos.'
 * El servidor no dice cuántos intentos van, para no revelar si el usuario existe: se cuentan aquí.
 */
export function textoConIntentosRestantes(mensaje: string, fallosSeguidos: number): string {
  if (mensaje.includes('bloqueada') || fallosSeguidos < DESDE_EL_FALLO) {
    return mensaje;
  }
  const restantes = INTENTOS_MAXIMOS - fallosSeguidos;
  if (restantes <= 0) {
    return `${mensaje} Su cuenta quedó bloqueada temporalmente.`;
  }
  return `${mensaje} Le ${restantes === 1 ? 'queda 1 intento' : `quedan ${restantes} intentos`}.`;
}
