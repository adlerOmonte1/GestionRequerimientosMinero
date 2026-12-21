import { provideHttpClient } from '@angular/common/http';
import { HttpTestingController, provideHttpClientTesting } from '@angular/common/http/testing';
import { TestBed } from '@angular/core/testing';
import { Router, provideRouter } from '@angular/router';

import { UsuarioSesion } from '@models/usuario.model';
import { crearUsuarioSesion } from '../../testing/fabricas';
import { AutenticacionService, elegirRutaDeEntrada } from './autenticacion.service';
import { SesionService } from './sesion.service';

describe('AutenticacionService (CU-01.1, ADR-09)', () => {
  let autenticacion: AutenticacionService;
  let sesion: SesionService;
  let servidorFalso: HttpTestingController;
  let router: Router;

  beforeEach(() => {
    TestBed.configureTestingModule({
      providers: [provideRouter([]), provideHttpClient(), provideHttpClientTesting()],
    });
    autenticacion = TestBed.inject(AutenticacionService);
    sesion = TestBed.inject(SesionService);
    servidorFalso = TestBed.inject(HttpTestingController);
    router = TestBed.inject(Router);
    spyOn(router, 'navigateByUrl').and.resolveTo(true);
  });

  afterEach(() => servidorFalso.verify());

  it('pide el token CSRF antes de enviar las credenciales y guarda al usuario', () => {
    let recibido: UsuarioSesion | undefined;
    autenticacion
      .iniciarSesion({ username: 'admin', clave: 'secreta' })
      .subscribe((usuario) => (recibido = usuario));

    servidorFalso.expectOne('/api/v1/sesion/csrf/').flush({ token: 'abc' });
    const inicio = servidorFalso.expectOne('/api/v1/sesion/iniciar/');
    expect(inicio.request.body).toEqual({ username: 'admin', clave: 'secreta' });
    inicio.flush(crearUsuarioSesion());

    expect(recibido?.username).toBe('admin.prueba');
    expect(sesion.autenticado()).toBeTrue();
  });

  it('al abrir la aplicación pregunta una sola vez quién es; un 401 significa «sin sesión»', () => {
    let usuario: UsuarioSesion | null | undefined;
    autenticacion.recuperarSesion().subscribe((respuesta) => (usuario = respuesta));
    servidorFalso.expectOne('/api/v1/sesion/actual/').flush(null, { status: 401, statusText: 'Sin sesión' });

    autenticacion.recuperarSesion().subscribe((respuesta) => (usuario = respuesta));

    expect(usuario).toBeNull();
    expect(sesion.consultada()).toBeTrue();
    servidorFalso.expectNone('/api/v1/sesion/actual/');
  });

  it('cerrar la sesión la olvida y vuelve al inicio de sesión, aunque el servidor falle', () => {
    sesion.guardarUsuario(crearUsuarioSesion());

    autenticacion.cerrarSesion().subscribe();
    servidorFalso.expectOne('/api/v1/sesion/cerrar/').flush(null, { status: 500, statusText: 'Falla' });

    expect(sesion.autenticado()).toBeFalse();
    expect(router.navigateByUrl).toHaveBeenCalledWith('/acceso');
  });

  it('CA1.5: una sesión vencida guarda el motivo para la pantalla de inicio de sesión', () => {
    sesion.guardarUsuario(crearUsuarioSesion());

    autenticacion.expirarSesion('Su sesión venció. Inicie sesión de nuevo.');

    expect(autenticacion.motivoCierre()).toBe('Su sesión venció. Inicie sesión de nuevo.');
    expect(sesion.autenticado()).toBeFalse();
  });

  it('con la clave temporal entra a cambiarla; si no, al inicio (CU-01.3 CA3.4)', () => {
    expect(elegirRutaDeEntrada(true)).toBe('/cambiar-clave');
    expect(elegirRutaDeEntrada(false)).toBe('/inicio');
  });
});
