/** Iniciales para el círculo de una persona. Ejemplo: ('Felix', 'Verde Sosa') → 'FV'. */
export function iniciales(nombres: string, apellidos: string): string {
  const primeraLetra = (texto: string) => texto.trim().charAt(0).toUpperCase();
  return primeraLetra(nombres) + primeraLetra(apellidos);
}

/** Nombres y apellidos en una sola línea. Ejemplo: ('Felix', 'Verde Sosa') → 'Felix Verde Sosa'. */
export function unirNombreCompleto(nombres: string, apellidos: string): string {
  return `${nombres} ${apellidos}`;
}
