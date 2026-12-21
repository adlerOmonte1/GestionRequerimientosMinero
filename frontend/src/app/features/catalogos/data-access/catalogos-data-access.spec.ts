import { provideHttpClient } from '@angular/common/http';
import { HttpTestingController, provideHttpClientTesting } from '@angular/common/http/testing';
import { TestBed } from '@angular/core/testing';

import { CatalogosApiService } from './catalogos-api.service';
import { ParametrosApiService } from './parametros-api.service';

describe('CatalogosApiService y ParametrosApiService (rutas del D08 §6)', () => {
  let catalogosApi: CatalogosApiService;
  let parametrosApi: ParametrosApiService;
  let servidorFalso: HttpTestingController;

  beforeEach(() => {
    TestBed.configureTestingModule({ providers: [provideHttpClient(), provideHttpClientTesting()] });
    catalogosApi = TestBed.inject(CatalogosApiService);
    parametrosApi = TestBed.inject(ParametrosApiService);
    servidorFalso = TestBed.inject(HttpTestingController);
  });

  afterEach(() => servidorFalso.verify());

  it('lista un catálogo con los desactivados y la página', () => {
    catalogosApi.listarValoresDelCatalogo('motivos-no-envio', { incluir_inactivos: true }, 2).subscribe();

    servidorFalso
      .expectOne('/api/v1/catalogos/motivos-no-envio/?incluir_inactivos=1&page=2')
      .flush({ count: 0, results: [] });
  });

  it('agrega por POST y edita por PATCH solo lo que cambió', () => {
    catalogosApi.agregarValorAlCatalogo('unidades-medida', { nombre: 'Bolsa', grupo: 'EMPAQUE' }).subscribe();
    catalogosApi.editarValorDelCatalogo('talleres', 4, { telefono: '962 509 881' }).subscribe();

    const alta = servidorFalso.expectOne('/api/v1/catalogos/unidades-medida/');
    expect(alta.request.method).toBe('POST');
    expect(alta.request.body).toEqual({ nombre: 'Bolsa', grupo: 'EMPAQUE' });
    alta.flush({});
    const edicion = servidorFalso.expectOne('/api/v1/catalogos/talleres/4/');
    expect(edicion.request.method).toBe('PATCH');
    expect(edicion.request.body).toEqual({ telefono: '962 509 881' });
    edicion.flush({});
  });

  it('desactivar y activar van por POST a su subruta: nada se borra (HU01 CA4.4)', () => {
    catalogosApi.desactivarValorDelCatalogo('items', 9).subscribe();
    catalogosApi.activarValorDelCatalogo('items', 9).subscribe();

    for (const accion of ['desactivar', 'activar']) {
      const peticion = servidorFalso.expectOne(`/api/v1/catalogos/items/9/${accion}/`);
      expect(peticion.request.method).toBe('POST');
      peticion.flush({});
    }
  });

  it('cambia el valor de un parámetro por su clave (HU01 CA6.1)', () => {
    parametrosApi.listarParametrosDeOperacion().subscribe();
    parametrosApi.cambiarValorDelParametro({ clave: 'plazo_alerta_urgente_min', valor: '45' }).subscribe();

    servidorFalso.expectOne('/api/v1/catalogos/parametros/').flush({ count: 0, results: [] });
    const cambio = servidorFalso.expectOne('/api/v1/catalogos/parametros/plazo_alerta_urgente_min/');
    expect(cambio.request.method).toBe('PATCH');
    expect(cambio.request.body).toEqual({ valor: '45' });
    cambio.flush({});
  });
});
