import { provideHttpClient } from '@angular/common/http';
import { HttpTestingController, provideHttpClientTesting } from '@angular/common/http/testing';
import { TestBed } from '@angular/core/testing';

import { API_URL } from '@core/http/api-url.token';
import { DespachosApiService } from './despachos-api.service';

describe('DespachosApiService (HU05, HU06)', () => {
  let despachosApi: DespachosApiService;
  let servidor: HttpTestingController;

  beforeEach(() => {
    TestBed.configureTestingModule({
      providers: [provideHttpClient(), provideHttpClientTesting(), { provide: API_URL, useValue: '/api' }],
    });
    despachosApi = TestBed.inject(DespachosApiService);
    servidor = TestBed.inject(HttpTestingController);
  });

  afterEach(() => servidor.verify());

  it('filtra la lista por estado y página, sin mandar los filtros vacíos (HU05 CA2.1)', () => {
    despachosApi.listarDespachos({ estado: 'ANULADO', sentido: null }, 2).subscribe();

    const pedido = servidor.expectOne((peticion) => peticion.url === '/api/despachos/');
    expect(pedido.request.params.toString()).toBe('estado=ANULADO&page=2');
    pedido.flush({ count: 0, next: null, previous: null, results: [] });
  });

  it('confirma la recepción con las líneas y la versión que se vio (HU06 CA1.1, RN22)', () => {
    const linea = {
      detalle: 7,
      cantidad_recibida: '5',
      estado_recepcion: 'FALTANTE',
      comentario: null,
    } as const;

    despachosApi.confirmarRecepcionDelDespacho('DES-2026-00001', [linea], 3).subscribe();

    const pedido = servidor.expectOne('/api/despachos/DES-2026-00001/recepcion/');
    expect(pedido.request.body).toEqual({ lineas: [linea], version: 3 });
    pedido.flush({});
  });

  it('pide la reposición por la ruta de recepción (HU06 CA3.1)', () => {
    despachosApi.pedirReposicionDelItem('DES-2026-00001', 9).subscribe();

    const pedido = servidor.expectOne('/api/despachos/DES-2026-00001/recepcion/');
    expect(pedido.request.body).toEqual({ reponer: 9 });
    pedido.flush({});
  });

  it('según el sentido pide los equipos reparados o los averiados (HU07 CA4.1)', () => {
    despachosApi.listarEquiposParaViajar('HACIA_MINA').subscribe();
    despachosApi.listarEquiposParaViajar('HACIA_OFICINA').subscribe();

    const vacia = { count: 0, next: null, previous: null, results: [] };
    servidor.expectOne('/api/ordenes/?estado=EN_ALMACEN&page=1').flush(vacia);
    servidor.expectOne('/api/ordenes/?estado=REPORTADO&page=1').flush(vacia);
  });

  it('anula con motivo y versión; no hay forma de borrar (HU05 CA5.1)', () => {
    despachosApi.anularDespacho('DES-2026-00001', 'Duplicado', 1).subscribe();

    const pedido = servidor.expectOne('/api/despachos/DES-2026-00001/anular/');
    expect(pedido.request.method).toBe('POST');
    expect(pedido.request.body).toEqual({ motivo: 'Duplicado', version: 1 });
    pedido.flush({});
  });
});
