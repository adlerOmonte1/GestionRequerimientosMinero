import { provideHttpClient } from '@angular/common/http';
import { HttpTestingController, provideHttpClientTesting } from '@angular/common/http/testing';
import { Injectable } from '@angular/core';
import { TestBed } from '@angular/core/testing';

import { CrudServiceBase } from './crud-service-base';

interface Cosa {
  id: number;
}

@Injectable()
class CosasApi extends CrudServiceBase<Cosa> {
  protected readonly recurso = 'cosas';
  archivar(id: number) {
    return this.enviarAccionConNombre(id, 'archivar');
  }
}

describe('CrudServiceBase', () => {
  let servicio: CosasApi;
  let http: HttpTestingController;

  beforeEach(() => {
    TestBed.configureTestingModule({
      providers: [CosasApi, provideHttpClient(), provideHttpClientTesting()],
    });
    servicio = TestBed.inject(CosasApi);
    http = TestBed.inject(HttpTestingController);
  });

  afterEach(() => http.verify());

  it('lista por página con los filtros y la barra final que exige Django', () => {
    servicio.listar(2, { rol: 'OFICINA', activo: true }).subscribe();

    const peticion = http.expectOne((peticion) => peticion.url === '/api/v1/cosas/');
    expect(peticion.request.params.get('page')).toBe('2');
    expect(peticion.request.params.get('rol')).toBe('OFICINA');
    expect(peticion.request.params.get('activo')).toBe('true');
  });

  it('crea con POST, modifica con PATCH y ejecuta acciones con POST nombrado', () => {
    servicio.crear({ a: 1 }).subscribe();
    expect(http.expectOne('/api/v1/cosas/').request.method).toBe('POST');

    servicio.modificar(7, { a: 2 }).subscribe();
    expect(http.expectOne('/api/v1/cosas/7/').request.method).toBe('PATCH');

    servicio.archivar(7).subscribe();
    expect(http.expectOne('/api/v1/cosas/7/archivar/').request.method).toBe('POST');
  });

  it('no ofrece eliminar: nada se borra (RN19)', () => {
    expect('eliminar' in servicio).toBeFalse();
  });
});
