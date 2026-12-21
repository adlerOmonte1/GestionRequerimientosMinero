import { HttpClient, provideHttpClient, withInterceptors } from '@angular/common/http';
import { HttpTestingController, provideHttpClientTesting } from '@angular/common/http/testing';
import { TestBed } from '@angular/core/testing';

import { leerCookie } from './cookies';
import { credencialesInterceptor } from './credenciales.interceptor';

describe('credencialesInterceptor (ADR-09)', () => {
  let http: HttpClient;
  let servidorFalso: HttpTestingController;

  beforeEach(() => {
    TestBed.configureTestingModule({
      providers: [
        provideHttpClient(withInterceptors([credencialesInterceptor])),
        provideHttpClientTesting(),
      ],
    });
    document.cookie = 'csrftoken=token-de-prueba; path=/';
    http = TestBed.inject(HttpClient);
    servidorFalso = TestBed.inject(HttpTestingController);
  });

  afterEach(() => (document.cookie = 'csrftoken=; path=/; max-age=0'));

  it('envía la cookie siempre y el token CSRF solo en lo que cambia datos', () => {
    http.get('/api/v1/usuarios/').subscribe();
    http.post('/api/v1/usuarios/', {}).subscribe();

    const lectura = servidorFalso.expectOne((peticion) => peticion.method === 'GET');
    const escritura = servidorFalso.expectOne((peticion) => peticion.method === 'POST');
    expect(lectura.request.withCredentials).toBeTrue();
    expect(lectura.request.headers.has('X-CSRFToken')).toBeFalse();
    expect(escritura.request.headers.get('X-CSRFToken')).toBe('token-de-prueba');
  });

  it('a un sitio ajeno no le envía ni la cookie ni el token', () => {
    http.post('https://otro.sitio/recurso', {}).subscribe();

    const peticion = servidorFalso.expectOne('https://otro.sitio/recurso');
    expect(peticion.request.withCredentials).toBeFalse();
    expect(peticion.request.headers.has('X-CSRFToken')).toBeFalse();
  });

  it('lee el valor de una cookie', () => {
    expect(leerCookie('a=1; csrftoken=xyz', 'csrftoken')).toBe('xyz');
    expect(leerCookie('a=1', 'csrftoken')).toBeNull();
  });
});
