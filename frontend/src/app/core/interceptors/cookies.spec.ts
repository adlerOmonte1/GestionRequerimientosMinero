import { leerCookie } from './cookies';

describe('leerCookie', () => {
  it('encuentra una cookie entre varias', () => {
    expect(leerCookie('a=1; csrftoken=xyz; b=2', 'csrftoken')).toBe('xyz');
  });

  it('devuelve null si no existe', () => {
    expect(leerCookie('a=1', 'csrftoken')).toBeNull();
  });

  it('conserva los signos = del valor', () => {
    expect(leerCookie('t=a=b', 't')).toBe('a=b');
  });
});
