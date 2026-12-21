import { provideHttpClient } from '@angular/common/http';
import { HttpTestingController, provideHttpClientTesting } from '@angular/common/http/testing';
import { TestBed } from '@angular/core/testing';

import { AuditoriaApiService } from './auditoria-api.service';

describe('AuditoriaApiService (rutas del D08 §6)', () => {
  let auditoriaApi: AuditoriaApiService;
  let servidorFalso: HttpTestingController;

  beforeEach(() => {
    TestBed.configureTestingModule({ providers: [provideHttpClient(), provideHttpClientTesting()] });
    auditoriaApi = TestBed.inject(AuditoriaApiService);
    servidorFalso = TestBed.inject(HttpTestingController);
  });

  afterEach(() => servidorFalso.verify());

  it('envía solo los filtros con valor, y la página (HU09 CA4.1)', () => {
    const filtro = {
      buscar: '',
      usuario: 3,
      entidad: '',
      accion: 'CREAR' as const,
      desde: '2026-12-01',
      hasta: '',
    };

    auditoriaApi.listarEventosDeAuditoria(filtro, 2).subscribe();

    servidorFalso
      .expectOne('/api/v1/auditoria/?usuario=3&accion=CREAR&desde=2026-12-01&page=2')
      .flush({ count: 0, results: [] });
  });

  it('para el filtro de usuarios junta todas las páginas', () => {
    let usernames: string[] = [];
    auditoriaApi.listarUsuariosParaElFiltro().subscribe((usuarios) => {
      usernames = usuarios.map((usuario) => usuario.username);
    });

    servidorFalso
      .expectOne('/api/v1/usuarios/?page=1')
      .flush({ count: 2, next: 'x', previous: null, results: [{ username: 'ana' }] });
    servidorFalso
      .expectOne('/api/v1/usuarios/?page=2')
      .flush({ count: 2, next: null, previous: 'x', results: [{ username: 'beto' }] });

    expect(usernames).toEqual(['ana', 'beto']);
  });
});
