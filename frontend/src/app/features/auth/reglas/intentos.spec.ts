import { textoConIntentosRestantes } from './intentos';

describe('textoConIntentosRestantes (D05 W01, HU01 CA1.3)', () => {
  const MENSAJE = 'Usuario o contraseña incorrectos.';

  it('no dice nada en los dos primeros fallos', () => {
    expect(textoConIntentosRestantes(MENSAJE, 1)).toBe(MENSAJE);
    expect(textoConIntentosRestantes(MENSAJE, 2)).toBe(MENSAJE);
  });

  it('desde el tercer fallo informa los intentos que quedan', () => {
    expect(textoConIntentosRestantes(MENSAJE, 3)).toBe(`${MENSAJE} Le quedan 2 intentos.`);
    expect(textoConIntentosRestantes(MENSAJE, 4)).toBe(`${MENSAJE} Le queda 1 intento.`);
  });

  it('al quinto fallo avisa que la cuenta quedó bloqueada', () => {
    expect(textoConIntentosRestantes(MENSAJE, 5)).toContain('bloqueada temporalmente');
  });

  it('si el servidor ya dijo que está bloqueada, no agrega nada', () => {
    const bloqueada = 'Su cuenta está bloqueada temporalmente.';
    expect(textoConIntentosRestantes(bloqueada, 6)).toBe(bloqueada);
  });
});
