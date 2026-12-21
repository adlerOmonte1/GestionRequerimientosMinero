import { UsuarioSesion } from '@models/usuario.model';

/**
 * Elige la palabra en singular o en plural según la cantidad, sin escribir la cantidad. Sirve
 * cuando la cifra va aparte (por ejemplo, en negrita).
 *
 * Ejemplos:
 *   elegirPalabraSegunCantidad(1, 'pedido', 'pedidos') → 'pedido'
 *   elegirPalabraSegunCantidad(3, 'pedido', 'pedidos') → 'pedidos'
 *   elegirPalabraSegunCantidad(0, 'pedido', 'pedidos') → 'pedidos'
 */
export function elegirPalabraSegunCantidad(cantidad: number, singular: string, plural: string): string {
  if (cantidad === 1) {
    return singular;
  }
  return plural;
}

/**
 * Escribe una cantidad con su palabra en singular o en plural, según corresponda.
 *
 * Ejemplos:
 *   escribirCantidadEnSingularOPlural(1, 'pedido', 'pedidos') → '1 pedido'
 *   escribirCantidadEnSingularOPlural(3, 'pedido', 'pedidos') → '3 pedidos'
 *   escribirCantidadEnSingularOPlural(0, 'pedido', 'pedidos') → '0 pedidos'
 */
export function escribirCantidadEnSingularOPlural(
  cantidad: number,
  singular: string,
  plural: string,
): string {
  const palabra = elegirPalabraSegunCantidad(cantidad, singular, plural);
  return `${cantidad} ${palabra}`;
}

/**
 * Une una lista de palabras como se escribe en español: con comas y una «y» antes de la última.
 *
 * Ejemplos:
 *   unirConComasEY(['Clavos']) → 'Clavos'
 *   unirConComasEY(['Clavos', 'Tornillos']) → 'Clavos y Tornillos'
 *   unirConComasEY(['Clavos', 'Tornillos', 'Arandelas']) → 'Clavos, Tornillos y Arandelas'
 *   unirConComasEY([]) → ''
 */
export function unirConComasEY(palabras: readonly string[]): string {
  if (palabras.length <= 1) {
    return palabras.join(''); // [] → ''; ['Clavos'] → 'Clavos'
  }
  const todasMenosLaUltima = palabras.slice(0, palabras.length - 1); // ['Clavos', 'Tornillos']
  const ultima = palabras[palabras.length - 1]; // 'Arandelas'
  return `${todasMenosLaUltima.join(', ')} y ${ultima}`; // 'Clavos, Tornillos y Arandelas'
}

/**
 * El nombre con el que se muestra a un usuario: sus nombres y apellidos o, si no los tiene, su usuario.
 *
 * Ejemplos:
 *   nombres 'Rosa', apellidos 'Palomino', username 'rpalomino' → 'Rosa Palomino'
 *   nombres '', apellidos '', username 'rpalomino' → 'rpalomino'
 */
export function escribirNombreDelUsuario(
  usuario: Pick<UsuarioSesion, 'nombres' | 'apellidos' | 'username'>,
): string {
  const nombreCompleto = `${usuario.nombres} ${usuario.apellidos}`.trim();
  if (nombreCompleto) {
    return nombreCompleto;
  }
  return usuario.username;
}
