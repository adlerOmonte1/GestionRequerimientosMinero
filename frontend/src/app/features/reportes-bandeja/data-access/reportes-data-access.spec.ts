import { provideHttpClient } from '@angular/common/http';
import { HttpTestingController, provideHttpClientTesting } from '@angular/common/http/testing';
import { TestBed } from '@angular/core/testing';

import { BusquedaApiService } from './busqueda-api.service';
import { ReportesApiService } from './reportes-api.service';

describe('data-access de reportes y búsqueda', () => {
  let servidor: HttpTestingController;

  beforeEach(() => {
    TestBed.configureTestingModule({ providers: [provideHttpClient(), provideHttpClientTesting()] });
    servidor = TestBed.inject(HttpTestingController);
  });

  afterEach(() => servidor.verify());

  it('pide los indicadores del periodo y omite la fecha vacía (HU10 CA2.1)', () => {
    TestBed.inject(ReportesApiService).calcularIndicadores({ desde: '2026-12-01', hasta: '' }).subscribe();

    const peticion = servidor.expectOne((pedido) => pedido.url.endsWith('/reportes/indicadores/'));
    expect(peticion.request.params.toString()).toBe('desde=2026-12-01');
    peticion.flush({});
  });

  it('pide un reporte por su tipo (HU10 CA1.1)', () => {
    TestBed.inject(ReportesApiService)
      .emitirReporte('faltantes-por-despacho', { desde: '', hasta: '' })
      .subscribe();

    servidor.expectOne((pedido) => pedido.url.endsWith('/reportes/faltantes-por-despacho/')).flush({});
  });

  it('exporta con los mismos filtros y formato xlsx (HU10 CA3.1)', () => {
    TestBed.inject(BusquedaApiService)
      .exportarResultados('despachos', { buscar: 'perno', desde: '', hasta: '' })
      .subscribe();

    const peticion = servidor.expectOne((pedido) => pedido.url.endsWith('/despachos/'));
    expect(peticion.request.params.toString()).toBe('buscar=perno&formato=xlsx');
    expect(peticion.request.responseType).toBe('blob');
    peticion.flush(new Blob());
  });

  it('busca cada grupo en su listado, con su página (HU09 CA3.3)', () => {
    const busqueda = TestBed.inject(BusquedaApiService);
    busqueda.buscarOrdenes({ buscar: 'bomba', desde: '', hasta: '' }, 2).subscribe();
    busqueda.buscarVehiculos('bkr').subscribe();

    const ordenes = servidor.expectOne((pedido) => pedido.url.endsWith('/ordenes/'));
    const vehiculos = servidor.expectOne((pedido) => pedido.url.endsWith('/vehiculos/'));
    expect(ordenes.request.params.toString()).toBe('buscar=bomba&page=2');
    expect(vehiculos.request.params.toString()).toBe('placa=bkr&page=1');
    ordenes.flush({});
    vehiculos.flush({});
  });
});
