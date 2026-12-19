import { FechaLimaPipe } from '../pipes/fecha-lima.pipe';
import { formatearFechaLima } from './fechas';
import { iniciales } from './texto';

describe('fechas en hora de Lima (CG7)', () => {
  it('convierte de UTC a hora de Perú en el formato dd/mm/aaaa hh:mm', () => {
    expect(formatearFechaLima(new Date('2026-12-18T15:30:00Z'))).toBe('18/12/2026 10:30');
  });

  it('cruza la medianoche: 03:00 UTC es 22:00 del día anterior en Perú', () => {
    expect(formatearFechaLima(new Date('2026-12-18T03:00:00Z'))).toBe('17/12/2026 22:00');
  });

  it('el pipe muestra una raya cuando no hay fecha', () => {
    const pipe = new FechaLimaPipe();
    expect(pipe.transform(null)).toBe('—');
    expect(pipe.transform('2026-12-18T15:30:00Z')).toBe('18/12/2026 10:30');
  });

  it('una fecha inválida no rompe la pantalla', () => {
    expect(formatearFechaLima(new Date('no es una fecha'))).toBe('—');
  });
});

describe('iniciales', () => {
  it('toma la primera letra de los nombres y de los apellidos', () => {
    expect(iniciales('Felix', 'Verde Sosa')).toBe('FV');
    expect(iniciales(' ana', 'ríos')).toBe('AR');
  });
});
