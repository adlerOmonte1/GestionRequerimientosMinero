import { FormControl, FormGroup } from '@angular/forms';
import { Subject, of, throwError } from 'rxjs';

import { ErrorApi } from '@models/error-api.model';
import { EnvioFormulario } from './envio-formulario';
import { ERROR_SERVIDOR, aplicarErrorEnFormulario, textoDeError } from './errores-formulario';
import { decimalPositivo, enteroPositivo, igualAlCampo, normalizarDecimal } from './validadores';

describe('aplicarErrorEnFormulario', () => {
  it('marca en cada control el texto que mandó el servidor para su campo', () => {
    const formulario = new FormGroup({ username: new FormControl(''), nombres: new FormControl('') });

    aplicarErrorEnFormulario(
      formulario,
      new ErrorApi(400, 'ValidacionNegocio', 'Revise los datos enviados.', {
        username: 'El nombre de usuario ya está registrado.',
        campo_inexistente: 'Se ignora',
      }),
    );

    expect(formulario.controls.username.errors?.[ERROR_SERVIDOR]).toBe(
      'El nombre de usuario ya está registrado.',
    );
    expect(formulario.controls.username.touched).toBeTrue();
    expect(formulario.controls.nombres.errors).toBeNull();
  });
});

describe('textoDeError', () => {
  it('prioriza el texto del servidor y traduce los validadores', () => {
    expect(textoDeError(null)).toBeNull();
    expect(
      textoDeError({ [ERROR_SERVIDOR]: 'El nombre de usuario ya está registrado', required: true }),
    ).toBe('El nombre de usuario ya está registrado');
    expect(textoDeError({ required: true })).toBe('Campo obligatorio');
    expect(textoDeError({ minlength: { requiredLength: 8 } })).toContain('8');
    expect(textoDeError({ maxlength: { requiredLength: 6 } })).toContain('6');
    expect(textoDeError({ min: { min: 1 } })).toContain('1');
    expect(textoDeError({ pattern: true })).toBe('El formato no es válido');
    expect(textoDeError({ decimal: true })).toContain('decimales');
    expect(textoDeError({ noCoincide: true })).toBe('Las contraseñas no coinciden');
    expect(textoDeError({ desconocido: true })).toBe('Valor no válido');
  });
});

describe('decimalPositivo', () => {
  const validar = (valor: string) => decimalPositivo()(new FormControl(valor));

  it('acepta números positivos con punto o coma y hasta dos decimales', () => {
    expect(validar('')).toBeNull();
    expect(validar('30')).toBeNull();
    expect(validar('20.5')).toBeNull();
    expect(validar('20,55')).toBeNull();
  });

  it('rechaza cero, negativos, texto y más de dos decimales', () => {
    expect(validar('0')).toEqual({ decimal: true });
    expect(validar('-3')).toEqual({ decimal: true });
    expect(validar('abc')).toEqual({ decimal: true });
    expect(validar('1.234')).toEqual({ decimal: true });
  });

  it('normaliza la coma decimal del teclado en español', () => {
    expect(normalizarDecimal(' 20,5 ')).toBe('20.5');
  });
});

describe('EnvioFormulario', () => {
  it('marca el envío en curso y lo termina', () => {
    const envio = new EnvioFormulario();
    const respuesta = new Subject<number>();
    let resultado = 0;

    envio.ejecutar(respuesta, (valor) => (resultado = valor));
    expect(envio.enviando()).toBeTrue();
    respuesta.next(5);
    respuesta.complete();

    expect(resultado).toBe(5);
    expect(envio.enviando()).toBeFalse();
  });

  it('guarda el ErrorApi y lo pinta en el formulario', () => {
    const envio = new EnvioFormulario();
    const formulario = new FormGroup({ ruc: new FormControl('') });
    const error = new ErrorApi(400, 'X', 'Datos inválidos', { ruc: 'Once dígitos' });

    envio.ejecutar(
      throwError(() => error),
      () => fail('no debía terminar'),
      formulario,
    );

    expect(envio.error()).toBe(error);
    expect(formulario.controls.ruc.errors?.[ERROR_SERVIDOR]).toBe('Once dígitos');
    envio.limpiar();
    expect(envio.error()).toBeNull();
  });

  it('un error que no es de la API se registra y se informa como inesperado', () => {
    const envio = new EnvioFormulario();
    spyOn(console, 'error');
    envio.ejecutar(
      throwError(() => new TypeError('falla')),
      () => undefined,
    );
    expect(console.error).toHaveBeenCalled();
    expect(envio.error()?.codigo).toBe('ErrorInesperado');
    expect(envio.enviando()).toBeFalse();
  });

  it('limpia el error anterior al reenviar', () => {
    const envio = new EnvioFormulario();
    envio.error.set(new ErrorApi(400, 'X', 'antes'));
    envio.ejecutar(of(1), () => undefined);
    expect(envio.error()).toBeNull();
  });
});

describe('igualAlCampo', () => {
  it('la confirmación debe ser igual a la contraseña nueva', () => {
    const formulario = new FormGroup({
      clave_nueva: new FormControl('Abc-12345'),
      confirmacion: new FormControl('', igualAlCampo('clave_nueva')),
    });

    formulario.controls.confirmacion.setValue('Otra-clave');
    expect(formulario.controls.confirmacion.errors).toEqual({ noCoincide: true });

    formulario.controls.confirmacion.setValue('Abc-12345');
    expect(formulario.controls.confirmacion.errors).toBeNull();
  });
});

describe('enteroPositivo', () => {
  const validarEntero = (numeroEscrito: string) => enteroPositivo()(new FormControl(numeroEscrito));

  it('acepta un entero mayor que cero, como 30 minutos', () => {
    expect(validarEntero('30')).toBeNull();
    expect(validarEntero(' 45 ')).toBeNull();
    expect(validarEntero('')).toBeNull();
  });

  it('rechaza cero, negativos, decimales y texto (HU01 CA6.2)', () => {
    expect(validarEntero('0')).toEqual({ entero: true });
    expect(validarEntero('-5')).toEqual({ entero: true });
    expect(validarEntero('2.5')).toEqual({ entero: true });
    expect(validarEntero('media hora')).toEqual({ entero: true });
    expect(textoDeError({ entero: true })).toBe('Ingrese un número entero mayor que cero');
  });
});
