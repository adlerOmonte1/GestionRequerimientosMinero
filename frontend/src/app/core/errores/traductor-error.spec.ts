import { HttpErrorResponse } from '@angular/common/http';

import { CODIGO_ERROR, ErrorApi } from '@models/error-api.model';
import { TEXTO_ERROR } from './textos-error';
import { traducirErrorHttp } from './traductor-error';

/** La respuesta de error que entrega Angular cuando el servidor contesta con ese `status` y ese cuerpo. */
function crearRespuestaDeError(status: number, cuerpo: unknown): HttpErrorResponse {
  return new HttpErrorResponse({ status, error: cuerpo });
}

describe('traducirErrorHttp (D08 §3.3)', () => {
  it('conserva el mensaje literal y el campo de un error de negocio', async () => {
    const error = await traducirErrorHttp(
      crearRespuestaDeError(400, {
        error: 'ValidacionNegocio',
        mensaje: 'El nombre de usuario ya está registrado.',
        campo: 'username',
      }),
    );

    expect(error).toEqual(jasmine.any(ErrorApi));
    expect(error.codigo).toBe('ValidacionNegocio');
    expect(error.mensaje).toBe('El nombre de usuario ya está registrado.');
    expect(error.camposConError).toEqual({ username: 'El nombre de usuario ya está registrado.' });
  });

  it('une los textos de cada campo con la forma de DRF (`campos`)', async () => {
    const error = await traducirErrorHttp(
      crearRespuestaDeError(400, {
        error: 'ValidacionNegocio',
        mensaje: 'Revise los datos enviados.',
        campos: { nombres: ['Este campo es requerido.'], rol: ['No es una opción válida.', 'Elija otra.'] },
      }),
    );

    expect(error.mensaje).toBe('Revise los datos enviados.');
    expect(error.camposConError).toEqual({
      nombres: 'Este campo es requerido.',
      rol: 'No es una opción válida. Elija otra.',
    });
  });

  it('lee un error que llega dentro de un Blob (descargas)', async () => {
    const cuerpo = new Blob([JSON.stringify({ error: 'NoEncontrado', mensaje: 'El registro no existe.' })]);

    const error = await traducirErrorHttp(crearRespuestaDeError(404, cuerpo));

    expect(error.codigo).toBe('NoEncontrado');
    expect(error.mensaje).toBe('El registro no existe.');
  });

  it('distingue la falta de red y la falla del servidor sin cuerpo uniforme', async () => {
    const sinRed = await traducirErrorHttp(crearRespuestaDeError(0, null));
    const servidor = await traducirErrorHttp(crearRespuestaDeError(502, '<html>Bad gateway</html>'));
    const otro = await traducirErrorHttp(crearRespuestaDeError(404, { detail: 'No encontrado' }));

    expect(sinRed.codigo).toBe(CODIGO_ERROR.sinConexion);
    expect(sinRed.mensaje).toBe(TEXTO_ERROR.sinConexion);
    expect(sinRed.esDeRed).toBeTrue();
    expect(servidor.codigo).toBe(CODIGO_ERROR.errorDelServidor);
    expect(servidor.mensaje).toBe(TEXTO_ERROR.servidor);
    expect(otro.mensaje).toBe(TEXTO_ERROR.inesperado);
  });

  it('un pedido cortado por tiempo se informa como falla de red, con su propio texto', async () => {
    const cortado = new HttpErrorResponse({ status: 0, statusText: 'Tiempo de espera agotado' });

    const error = await traducirErrorHttp(cortado);

    expect(error.esDeRed).toBeTrue();
    expect(error.codigo).toBe(CODIGO_ERROR.sinConexion);
    expect(error.mensaje).toBe(TEXTO_ERROR.tiempoAgotado);
  });
});
