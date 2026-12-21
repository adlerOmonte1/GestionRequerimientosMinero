/**
 * El valor de una cookie del navegador, o `null` si no está.
 * Ejemplo: leerCookie('a=1; csrftoken=xyz', 'csrftoken') → 'xyz'.
 */
export function leerCookie(cookies: string, nombre: string): string | null {
  for (const par of cookies.split(';')) {
    const [clave, ...partesDelValor] = par.trim().split('=');
    if (clave === nombre) {
      return decodeURIComponent(partesDelValor.join('='));
    }
  }
  return null;
}
