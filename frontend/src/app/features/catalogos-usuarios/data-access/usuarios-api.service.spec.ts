import { provideHttpClient } from '@angular/common/http';
import { HttpTestingController, provideHttpClientTesting } from '@angular/common/http/testing';
import { TestBed } from '@angular/core/testing';

import { UsuariosApiService } from './usuarios-api.service';

describe('UsuariosApiService', () => {
  let api: UsuariosApiService;
  let http: HttpTestingController;

  beforeEach(() => {
    TestBed.configureTestingModule({ providers: [provideHttpClient(), provideHttpClientTesting()] });
    api = TestBed.inject(UsuariosApiService);
    http = TestBed.inject(HttpTestingController);
  });

  afterEach(() => http.verify());

  it('lista la página pedida (paginación de 20 del servidor)', () => {
    api.listar(3).subscribe();
    expect(http.expectOne((peticion) => peticion.url === '/api/v1/usuarios/').request.params.get('page')).toBe('3');
  });

  it('crea con POST y devuelve la clave temporal (HU01 CA2.1)', () => {
    let clave = '';
    api
      .crearUsuario({ username: 'jperez', nombres: 'Juan', apellidos: 'Pérez', rol: 'OFICINA' })
      .subscribe((resultado) => (clave = resultado.clave_temporal));
    http.expectOne('/api/v1/usuarios/').flush({ usuario: {}, clave_temporal: 'abc123XYZ789' });

    expect(clave).toBe('abc123XYZ789');
  });

  it('edita con PATCH en /usuarios/{id}/', () => {
    api.editarUsuario(5, { nombres: 'A', apellidos: 'B', rol: 'OFICINA', cargo: null }).subscribe();
    expect(http.expectOne('/api/v1/usuarios/5/').request.method).toBe('PATCH');
  });

  it('desactiva, activa y restablece con las acciones POST con nombre (HU01 CA2.3, CA3.4)', () => {
    api.desactivar(5).subscribe();
    api.activar(5).subscribe();
    api.restablecerClave(5).subscribe();

    expect(http.expectOne('/api/v1/usuarios/5/desactivar/').request.method).toBe('POST');
    expect(http.expectOne('/api/v1/usuarios/5/activar/').request.method).toBe('POST');
    expect(http.expectOne('/api/v1/usuarios/5/restablecer-clave/').request.method).toBe('POST');
  });
});
