import { provideHttpClient } from '@angular/common/http';
import { HttpTestingController, provideHttpClientTesting } from '@angular/common/http/testing';
import { TestBed } from '@angular/core/testing';

import { UsuariosApiService } from './usuarios-api.service';

describe('UsuariosApiService (rutas del D08 §6)', () => {
  let usuariosApi: UsuariosApiService;
  let servidorFalso: HttpTestingController;

  beforeEach(() => {
    TestBed.configureTestingModule({ providers: [provideHttpClient(), provideHttpClientTesting()] });
    usuariosApi = TestBed.inject(UsuariosApiService);
    servidorFalso = TestBed.inject(HttpTestingController);
  });

  afterEach(() => servidorFalso.verify());

  it('lista con los filtros no vacíos y la página', () => {
    usuariosApi.listarUsuariosConFiltros({ rol: 'OFICINA', is_active: null }, 2).subscribe();

    servidorFalso.expectOne('/api/v1/usuarios/?rol=OFICINA&page=2').flush({ count: 0, results: [] });
  });

  it('las acciones con nombre van por POST a su subruta: nada se borra (CA2.4)', () => {
    usuariosApi.desactivarUsuario(5).subscribe();
    usuariosApi.activarUsuario(5).subscribe();
    usuariosApi.restablecerClaveDelUsuario(5).subscribe();

    for (const accion of ['desactivar', 'activar', 'restablecer-clave']) {
      const peticion = servidorFalso.expectOne(`/api/v1/usuarios/5/${accion}/`);
      expect(peticion.request.method).toBe('POST');
      peticion.flush({});
    }
  });

  it('editar envía solo los cambios por PATCH', () => {
    usuariosApi.editarDatosDelUsuario(5, { cargo: 'Jefa de compras' }).subscribe();

    const peticion = servidorFalso.expectOne('/api/v1/usuarios/5/');
    expect(peticion.request.method).toBe('PATCH');
    expect(peticion.request.body).toEqual({ cargo: 'Jefa de compras' });
    peticion.flush({});
  });
});
