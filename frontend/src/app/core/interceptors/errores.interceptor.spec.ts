import { HttpClient, provideHttpClient, withInterceptors } from '@angular/common/http';
import { HttpTestingController, provideHttpClientTesting } from '@angular/common/http/testing';
import { TestBed } from '@angular/core/testing';
import { MatSnackBar } from '@angular/material/snack-bar';
import { Router } from '@angular/router';

import { AuthService } from '../auth/auth.service';
import { erroresInterceptor } from './errores.interceptor';

describe('erroresInterceptor', () => {
  let cliente: HttpClient;
  let http: HttpTestingController;
  let aviso: jasmine.SpyObj<MatSnackBar>;
  let router: jasmine.SpyObj<Router>;
  let auth: jasmine.SpyObj<AuthService>;

  beforeEach(() => {
    aviso = jasmine.createSpyObj('MatSnackBar', ['open']);
    router = jasmine.createSpyObj('Router', ['navigate']);
    auth = jasmine.createSpyObj('AuthService', ['limpiarSesion']);
    TestBed.configureTestingModule({
      providers: [
        provideHttpClient(withInterceptors([erroresInterceptor])),
        provideHttpClientTesting(),
        { provide: MatSnackBar, useValue: aviso },
        { provide: Router, useValue: router },
        { provide: AuthService, useValue: auth },
      ],
    });
    cliente = TestBed.inject(HttpClient);
    http = TestBed.inject(HttpTestingController);
  });

  afterEach(() => http.verify());

  function fallar(url: string, estado: number, cuerpo: object | null = null): number {
    let recibido = 0;
    cliente.get(url).subscribe({ error: (error) => (recibido = error.status) });
    http.expectOne(url).flush(cuerpo, { status: estado, statusText: 'Error' });
    return recibido;
  }

  it('una sesión vencida avisa y vuelve al inicio de sesión (HU01 CA1.5)', () => {
    expect(fallar('/api/v1/usuarios/', 401)).toBe(401);

    expect(auth.limpiarSesion).toHaveBeenCalled();
    expect(router.navigate).toHaveBeenCalledWith(['/acceso']);
    expect(aviso.open.calls.mostRecent().args[0]).toContain('sesión venció');
  });

  it('un 401 al consultar la propia sesión no redirige ni avisa', () => {
    fallar('/api/v1/sesion/actual/', 401);

    expect(router.navigate).not.toHaveBeenCalled();
    expect(aviso.open).not.toHaveBeenCalled();
  });

  it('un 403 muestra el mensaje de la API (HU01 CA1.6)', () => {
    fallar('/api/v1/usuarios/', 403, { error: 'SinPermiso', mensaje: 'Su perfil no tiene permiso.' });

    expect(aviso.open.calls.mostRecent().args[0]).toBe('Su perfil no tiene permiso.');
  });

  it('un 409 pide actualizar la pantalla', () => {
    fallar('/api/v1/usuarios/', 409, { error: 'ConflictoVersion', mensaje: 'Otro usuario lo cambió.' });

    expect(aviso.open.calls.mostRecent().args[0]).toBe('Otro usuario lo cambió. Actualice la pantalla.');
  });

  it('un error del servidor avisa con un texto general', () => {
    fallar('/api/v1/usuarios/', 500);

    expect(aviso.open.calls.mostRecent().args[0]).toContain('error en el servidor');
  });

  it('un 400 lo muestra el formulario, no el interceptor, y el error sigue su camino', () => {
    expect(fallar('/api/v1/usuarios/', 400, { error: 'ValidacionNegocio', mensaje: 'x' })).toBe(400);

    expect(aviso.open).not.toHaveBeenCalled();
  });
});
