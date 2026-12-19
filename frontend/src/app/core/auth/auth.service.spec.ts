import { provideHttpClient } from '@angular/common/http';
import { HttpTestingController, provideHttpClientTesting } from '@angular/common/http/testing';
import { TestBed } from '@angular/core/testing';

import { AuthService } from './auth.service';
import { UsuarioDeSesion } from './sesion.modelos';

const ADMINISTRADOR: UsuarioDeSesion = {
  id: 1,
  username: 'admin',
  nombres: 'Ada',
  apellidos: 'Admin',
  cargo: null,
  rol: 'ADMINISTRADOR',
  debe_cambiar_clave: false,
  ultimo_acceso: null,
};

describe('AuthService', () => {
  let servicio: AuthService;
  let http: HttpTestingController;

  beforeEach(() => {
    TestBed.configureTestingModule({ providers: [provideHttpClient(), provideHttpClientTesting()] });
    servicio = TestBed.inject(AuthService);
    http = TestBed.inject(HttpTestingController);
  });

  afterEach(() => http.verify());

  it('pide el token CSRF antes de iniciar sesión y guarda al usuario (HU01 CA1.1)', () => {
    let recibido: UsuarioDeSesion | undefined;
    servicio.iniciarSesion({ username: 'admin', clave: 'x' }).subscribe((usuario) => (recibido = usuario));

    http.expectOne('/api/v1/sesion/csrf/').flush({ token: 't' });
    const inicio = http.expectOne('/api/v1/sesion/iniciar/');
    expect(inicio.request.method).toBe('POST');
    expect(inicio.request.body).toEqual({ username: 'admin', clave: 'x' });
    inicio.flush(ADMINISTRADOR);

    expect(recibido).toEqual(ADMINISTRADOR);
    expect(servicio.usuario()).toEqual(ADMINISTRADOR);
    expect(servicio.perfil()).toBe('ADMINISTRADOR');
  });

  it('consulta la sesión una sola vez y después responde desde memoria', () => {
    const respuestas: (UsuarioDeSesion | null)[] = [];
    servicio.asegurarSesion().subscribe((usuario) => respuestas.push(usuario));
    http.expectOne('/api/v1/sesion/actual/').flush(ADMINISTRADOR);
    servicio.asegurarSesion().subscribe((usuario) => respuestas.push(usuario));

    expect(respuestas).toEqual([ADMINISTRADOR, ADMINISTRADOR]);
  });

  it('sin sesión (401) devuelve null y no repite la consulta (HU01 CA1.5)', () => {
    const respuestas: (UsuarioDeSesion | null)[] = [];
    servicio.asegurarSesion().subscribe((usuario) => respuestas.push(usuario));
    http
      .expectOne('/api/v1/sesion/actual/')
      .flush({ error: 'NoAutenticado' }, { status: 401, statusText: 'No' });
    servicio.asegurarSesion().subscribe((usuario) => respuestas.push(usuario));

    expect(respuestas).toEqual([null, null]);
  });

  it('un error distinto de 401 se propaga', () => {
    let estado = 0;
    servicio.asegurarSesion().subscribe({ error: (error) => (estado = error.status) });
    http.expectOne('/api/v1/sesion/actual/').flush('', { status: 500, statusText: 'Error' });

    expect(estado).toBe(500);
  });

  it('cerrar sesión olvida al usuario', () => {
    servicio.iniciarSesion({ username: 'admin', clave: 'x' }).subscribe();
    http.expectOne('/api/v1/sesion/csrf/').flush({});
    http.expectOne('/api/v1/sesion/iniciar/').flush(ADMINISTRADOR);

    servicio.cerrarSesion().subscribe();
    http.expectOne('/api/v1/sesion/cerrar/').flush(null, { status: 204, statusText: 'Sin contenido' });

    expect(servicio.usuario()).toBeNull();
  });

  it('cambiar la clave vuelve a leer la sesión: ya no debe cambiarla (HU01 CA3.4)', () => {
    servicio.cambiarClave({ clave_actual: 'a', clave_nueva: 'b' }).subscribe();
    http.expectOne('/api/v1/sesion/cambiar-clave/').flush({ mensaje: 'ok' });
    http.expectOne('/api/v1/sesion/actual/').flush(ADMINISTRADOR);

    expect(servicio.usuario()?.debe_cambiar_clave).toBeFalse();
  });
});
