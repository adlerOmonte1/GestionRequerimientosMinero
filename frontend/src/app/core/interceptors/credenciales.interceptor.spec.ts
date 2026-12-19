import { HttpClient, provideHttpClient, withInterceptors } from '@angular/common/http';
import { HttpTestingController, provideHttpClientTesting } from '@angular/common/http/testing';
import { TestBed } from '@angular/core/testing';

import { credencialesInterceptor } from './credenciales.interceptor';

describe('credencialesInterceptor', () => {
  let cliente: HttpClient;
  let http: HttpTestingController;

  beforeEach(() => {
    document.cookie = 'csrftoken=token-de-prueba';
    TestBed.configureTestingModule({
      providers: [provideHttpClient(withInterceptors([credencialesInterceptor])), provideHttpClientTesting()],
    });
    cliente = TestBed.inject(HttpClient);
    http = TestBed.inject(HttpTestingController);
  });

  afterEach(() => {
    document.cookie = 'csrftoken=; expires=Thu, 01 Jan 1970 00:00:00 GMT';
    http.verify();
  });

  it('envía la cookie de sesión y el token CSRF en una operación que cambia datos (ADR-09)', () => {
    cliente.post('/api/v1/usuarios/', {}).subscribe();

    const peticion = http.expectOne('/api/v1/usuarios/');
    expect(peticion.request.withCredentials).toBeTrue();
    expect(peticion.request.headers.get('X-CSRFToken')).toBe('token-de-prueba');
  });

  it('una consulta lleva la cookie pero no el token', () => {
    cliente.get('/api/v1/usuarios/').subscribe();

    const peticion = http.expectOne('/api/v1/usuarios/');
    expect(peticion.request.withCredentials).toBeTrue();
    expect(peticion.request.headers.has('X-CSRFToken')).toBeFalse();
  });

  it('no toca lo que no es de la API', () => {
    cliente.post('https://otro-sitio.com/x', {}).subscribe();

    const peticion = http.expectOne('https://otro-sitio.com/x');
    expect(peticion.request.withCredentials).toBeFalse();
    expect(peticion.request.headers.has('X-CSRFToken')).toBeFalse();
  });
});
