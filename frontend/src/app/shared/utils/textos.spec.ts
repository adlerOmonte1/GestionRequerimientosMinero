import { crearUsuarioSesion } from '../../testing/fabricas';
import { elegirPalabraSegunCantidad, escribirNombreDelUsuario, unirConComasEY } from './textos';

describe('elegirPalabraSegunCantidad', () => {
  it('usa el singular solo cuando la cantidad es 1', () => {
    expect(elegirPalabraSegunCantidad(1, 'bigbag', 'bigbags')).toBe('bigbag');
    expect(elegirPalabraSegunCantidad(0, 'bigbag', 'bigbags')).toBe('bigbags');
    expect(elegirPalabraSegunCantidad(4, 'bigbag', 'bigbags')).toBe('bigbags');
  });
});

describe('unirConComasEY', () => {
  it('une con comas y una «y» antes de la última palabra', () => {
    expect(unirConComasEY(['Clavos', 'Tornillos', 'Arandelas'])).toBe('Clavos, Tornillos y Arandelas');
    expect(unirConComasEY(['Clavos', 'Tornillos'])).toBe('Clavos y Tornillos');
  });

  it('con una sola palabra la deja igual, y sin palabras da un texto vacío', () => {
    expect(unirConComasEY(['Clavos'])).toBe('Clavos');
    expect(unirConComasEY([])).toBe('');
  });
});

describe('escribirNombreDelUsuario', () => {
  it('muestra el nombre completo y, si no lo hay, el usuario', () => {
    const conNombre = crearUsuarioSesion({ nombres: 'Rosa', apellidos: 'Palomino', username: 'rpalomino' });
    const sinNombre = crearUsuarioSesion({ nombres: '', apellidos: '', username: 'rpalomino' });

    expect(escribirNombreDelUsuario(conNombre)).toBe('Rosa Palomino');
    expect(escribirNombreDelUsuario(sinNombre)).toBe('rpalomino');
  });
});
