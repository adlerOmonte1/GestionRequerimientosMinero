import { HttpErrorResponse } from '@angular/common/http';
import { FormControl, FormGroup } from '@angular/forms';

import { aplicarErrorDeServidor, mensajeDeError } from './errores-formulario';

function error(cuerpo: unknown): HttpErrorResponse {
  return new HttpErrorResponse({ status: 400, error: cuerpo });
}

describe('errores de formulario', () => {
  const crear = () => new FormGroup({ username: new FormControl(''), nombres: new FormControl('') });

  it('pone el mensaje junto al campo que indica la API (HU01 CA2.2)', () => {
    const formulario = crear();
    const general = aplicarErrorDeServidor(
      formulario,
      error({ error: 'ValidacionNegocio', mensaje: 'Ya está registrado.', campo: 'username' }),
    );

    expect(formulario.get('username')?.errors).toEqual({ servidor: 'Ya está registrado.' });
    expect(general).toBeNull();
  });

  it('reparte los errores de formato por campo', () => {
    const formulario = crear();
    aplicarErrorDeServidor(
      formulario,
      error({ error: 'ValidacionNegocio', mensaje: 'Revise.', campos: { nombres: ['Obligatorio.'] } }),
    );

    expect(formulario.get('nombres')?.errors).toEqual({ servidor: 'Obligatorio.' });
  });

  it('un error sin campo devuelve el mensaje general', () => {
    const general = aplicarErrorDeServidor(
      crear(),
      error({ error: 'ValidacionNegocio', mensaje: 'No se puede.' }),
    );

    expect(general).toBe('No se puede.');
  });

  it('un error que no es de la API da un texto general en español', () => {
    expect(mensajeDeError(error('html'))).toContain('No se pudo completar');
    expect(mensajeDeError(new Error('x'))).toContain('No se pudo completar');
  });
});
