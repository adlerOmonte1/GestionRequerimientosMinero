import { HttpClient, provideHttpClient, withInterceptors } from '@angular/common/http';
import { HttpTestingController, provideHttpClientTesting } from '@angular/common/http/testing';
import { TestBed } from '@angular/core/testing';

import { ConexionService } from '../data/conexion.service';
import { conexionInterceptor } from './conexion.interceptor';

describe('conexionInterceptor', () => {
  let cliente: HttpClient;
  let http: HttpTestingController;
  let conexion: ConexionService;

  beforeEach(() => {
    TestBed.configureTestingModule({
      providers: [provideHttpClient(withInterceptors([conexionInterceptor])), provideHttpClientTesting()],
    });
    cliente = TestBed.inject(HttpClient);
    http = TestBed.inject(HttpTestingController);
    conexion = TestBed.inject(ConexionService);
  });

  afterEach(() => http.verify());

  it('un error de red marca «sin conexión»', () => {
    cliente.get('/api/v1/x/').subscribe({ error: () => undefined });
    http.expectOne('/api/v1/x/').error(new ProgressEvent('error'));

    expect(conexion.enLinea()).toBeFalse();
  });

  it('una respuesta del servidor devuelve a «en línea»', () => {
    conexion.marcar(false);
    cliente.get('/api/v1/x/').subscribe();
    http.expectOne('/api/v1/x/').flush({});

    expect(conexion.enLinea()).toBeTrue();
  });

  it('un error con respuesta (400) no significa falta de red', () => {
    conexion.marcar(true);
    cliente.get('/api/v1/x/').subscribe({ error: () => undefined });
    http.expectOne('/api/v1/x/').flush({}, { status: 400, statusText: 'Mal' });

    expect(conexion.enLinea()).toBeTrue();
  });
});
