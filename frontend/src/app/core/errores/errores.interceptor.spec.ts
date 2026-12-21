import { HttpClient, provideHttpClient, withInterceptors } from '@angular/common/http';
import { HttpTestingController, provideHttpClientTesting } from '@angular/common/http/testing';
import { TestBed, fakeAsync, flushMicrotasks } from '@angular/core/testing';
import { Router } from '@angular/router';

import { ErrorApi, MENSAJE_CLAVE_TEMPORAL } from '@models/error-api.model';
import { crearUsuarioSesion } from '../../testing/fabricas';
import { contextoSinSesion } from '../http/contexto-http';
import { NotificacionService } from '../notificacion/notificacion.service';
import { AutenticacionService, RUTA_CAMBIO_CLAVE } from '../sesion/autenticacion.service';
import { SesionService } from '../sesion/sesion.service';
import { MOTIVO_SESION_VENCIDA, erroresInterceptor } from './errores.interceptor';

describe('erroresInterceptor (D08 §3.3, D06 §8.2)', () => {
  let http: HttpClient;
  let servidorFalso: HttpTestingController;
  let autenticacion: jasmine.SpyObj<AutenticacionService>;
  let notificacion: jasmine.SpyObj<NotificacionService>;
  let router: jasmine.SpyObj<Router>;
  let sesion: SesionService;

  beforeEach(() => {
    autenticacion = jasmine.createSpyObj<AutenticacionService>('AutenticacionService', ['expirarSesion']);
    notificacion = jasmine.createSpyObj<NotificacionService>('NotificacionService', ['mostrarError']);
    router = jasmine.createSpyObj<Router>('Router', ['navigateByUrl']);
    TestBed.configureTestingModule({
      providers: [
        provideHttpClient(withInterceptors([erroresInterceptor])),
        provideHttpClientTesting(),
        { provide: AutenticacionService, useValue: autenticacion },
        { provide: NotificacionService, useValue: notificacion },
        { provide: Router, useValue: router },
      ],
    });
    sesion = TestBed.inject(SesionService);
    sesion.guardarUsuario(crearUsuarioSesion());
    http = TestBed.inject(HttpClient);
    servidorFalso = TestBed.inject(HttpTestingController);
  });

  /** Pide `url`, el servidor falso responde con ese `status` y ese cuerpo, y devuelve el error recibido. */
  function pedirYQueElServidorRechace(
    url: string,
    status: number,
    cuerpo: string | object,
  ): ErrorApi | undefined {
    let errorRecibido: ErrorApi | undefined;
    http.get(url).subscribe({ error: (error: ErrorApi) => (errorRecibido = error) });
    servidorFalso.expectOne(url).flush(cuerpo, { status, statusText: 'Rechazo' });
    flushMicrotasks(); // la traducción del error es asíncrona
    return errorRecibido;
  }

  it('entrega siempre un ErrorApi con el mensaje literal del servidor y su campo', fakeAsync(() => {
    const cuerpo = {
      error: 'ValidacionNegocio',
      mensaje: 'El nombre de usuario ya está registrado.',
      campo: 'username',
    };

    const error = pedirYQueElServidorRechace('/api/v1/usuarios/', 400, cuerpo);

    expect(error).toEqual(jasmine.any(ErrorApi));
    expect(error?.mensaje).toBe('El nombre de usuario ya está registrado.');
    expect(error?.camposConError).toEqual({ username: 'El nombre de usuario ya está registrado.' });
    expect(notificacion.mostrarError).not.toHaveBeenCalled();
  }));

  it('un 401 con sesión la da por vencida (CU-01.1 CA1.5)', fakeAsync(() => {
    const cuerpo = { error: 'NoAutenticado', mensaje: 'Inicie sesión para continuar.' };

    pedirYQueElServidorRechace('/api/v1/usuarios/', 401, cuerpo);

    expect(autenticacion.expirarSesion).toHaveBeenCalledWith(MOTIVO_SESION_VENCIDA);
  }));

  it('un 401 de la propia sesión no expira nada: lo muestra la pantalla', fakeAsync(() => {
    const cuerpo = { error: 'ValidacionNegocio', mensaje: 'Usuario o contraseña incorrectos.' };

    http
      .post('/api/v1/sesion/iniciar/', {}, { context: contextoSinSesion() })
      .subscribe({ error: () => undefined });
    servidorFalso.expectOne('/api/v1/sesion/iniciar/').flush(cuerpo, { status: 401, statusText: 'Rechazo' });
    flushMicrotasks();

    expect(autenticacion.expirarSesion).not.toHaveBeenCalled();
  }));

  it('la contraseña temporal pendiente lleva a cambiarla (CU-01.3 CA3.4)', fakeAsync(() => {
    const cuerpo = { error: 'SinPermiso', mensaje: MENSAJE_CLAVE_TEMPORAL };

    pedirYQueElServidorRechace('/api/v1/usuarios/', 403, cuerpo);

    expect(sesion.debeCambiarClave()).toBeTrue();
    expect(router.navigateByUrl).toHaveBeenCalledWith(RUTA_CAMBIO_CLAVE);
    expect(notificacion.mostrarError).not.toHaveBeenCalled();
  }));

  it('avisa el 403 de un perfil sin permiso y la falla del servidor (CU-01.1 CA1.6)', fakeAsync(() => {
    const perfilSinPermiso = {
      error: 'SinPermiso',
      mensaje: 'Su perfil no tiene permiso para esta operación.',
    };

    pedirYQueElServidorRechace('/api/v1/usuarios/', 403, perfilSinPermiso);
    pedirYQueElServidorRechace('/api/v1/usuarios/5/', 500, 'error');

    expect(notificacion.mostrarError).toHaveBeenCalledWith('Su perfil no tiene permiso para esta operación.');
    expect(notificacion.mostrarError).toHaveBeenCalledTimes(2);
  }));
});
