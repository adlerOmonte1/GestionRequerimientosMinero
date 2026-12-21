// PENDIENTE: P-01. Los intentos permitidos deben leerse de parametro_sistema; hoy es el del servidor.
// PENDIENTE: P-05. El servidor no dice cuántos fallos van, para no revelar si el usuario existe:
// se cuentan en el navegador.
export const INTENTOS_MAXIMOS = 5;
const DESDE_EL_FALLO = 3; // D05 §7.1: se informan los intentos restantes desde el tercer fallo

/**
 * Agrega al mensaje del servidor cuántos intentos quedan (D05 §7.1, W01, CU-01.1 CA1.3).
 * Ejemplo: ('Usuario o contraseña incorrectos.', 3) → '… Le quedan 2 intentos.'
 */
export function textoConIntentosRestantes(mensaje: string, fallosSeguidos: number): string {
  if (mensaje.includes('bloqueada') || fallosSeguidos < DESDE_EL_FALLO) {
    return mensaje;
  }
  const restantes = INTENTOS_MAXIMOS - fallosSeguidos;
  if (restantes <= 0) {
    return `${mensaje} Su cuenta quedó bloqueada temporalmente.`;
  }
  if (restantes === 1) {
    return `${mensaje} Le queda 1 intento.`;
  }
  return `${mensaje} Le quedan ${restantes} intentos.`;
}
