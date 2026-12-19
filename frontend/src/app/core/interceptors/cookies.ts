/** Valor de una cookie. Ejemplo: leerCookie('a=1; csrftoken=xyz', 'csrftoken') → 'xyz'. */
export function leerCookie(cookies: string, nombre: string): string | null {
  for (const par of cookies.split(';')) {
    const [clave, ...valor] = par.trim().split('=');
    if (clave === nombre) {
      return decodeURIComponent(valor.join('='));
    }
  }
  return null;
}
