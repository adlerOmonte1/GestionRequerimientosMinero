import { provideHttpClient } from '@angular/common/http';
import { HttpTestingController, provideHttpClientTesting } from '@angular/common/http/testing';
import { TestBed } from '@angular/core/testing';

import { crearBorrador, crearPagina, crearValorCatalogo } from '../../../testing/fabricas';
import { ListasDelPedido, ListasDelPedidoApiService } from './listas-del-pedido-api.service';
import { PedidosApiService } from './pedidos-api.service';

describe('data-access de pedidos (D08 §6)', () => {
  let pedidosApi: PedidosApiService;
  let listasApi: ListasDelPedidoApiService;
  let servidorFalso: HttpTestingController;
  const escrito = crearBorrador().pedido.items[0];

  beforeEach(() => {
    TestBed.configureTestingModule({ providers: [provideHttpClient(), provideHttpClientTesting()] });
    pedidosApi = TestBed.inject(PedidosApiService);
    listasApi = TestBed.inject(ListasDelPedidoApiService);
    servidorFalso = TestBed.inject(HttpTestingController);
  });

  afterEach(() => servidorFalso.verify());

  it('lista paginado, solo con los filtros elegidos (HU02 CA8.1, CA8.4)', () => {
    pedidosApi.listarPedidos({ mios: true, estado: null, buscar: '' }, 2).subscribe();

    const pedido = servidorFalso.expectOne((solicitud) => solicitud.url === '/api/v1/pedidos/');
    expect(pedido.request.params.keys().sort()).toEqual(['mios', 'page']);
    expect(pedido.request.params.get('page')).toBe('2');
    pedido.flush(crearPagina([]));
  });

  it('pide los que están en curso y los que tienen una consulta abierta (W02)', () => {
    pedidosApi.listarPedidosEnCurso('URGENTE').subscribe();
    pedidosApi.listarPedidosConConsulta().subscribe();

    const solicitudes = servidorFalso.match((solicitud) => solicitud.url === '/api/v1/pedidos/');
    expect(solicitudes[0].request.params.toString()).toContain('tipo=URGENTE');
    expect(solicitudes[0].request.params.has('en_curso')).toBeTrue();
    expect(solicitudes[1].request.params.has('con_consulta')).toBeTrue();
    solicitudes.forEach((solicitud) => solicitud.flush(crearPagina([])));
  });

  it('cada cambio viaja con la versión que se vio (HU02 CA5.1, CA6.1, RN22)', () => {
    pedidosApi.anularPedido('PED-2026-00041', 'Duplicado', 3).subscribe();
    pedidosApi.anularItem(11, 'Ya no se usa', 2).subscribe();
    pedidosApi.responderConsulta(11, 'De 14 pulgadas', 4).subscribe();
    pedidosApi.editarItem(11, escrito, 5, null).subscribe();

    const anular = servidorFalso.expectOne('/api/v1/pedidos/PED-2026-00041/anular/');
    expect(anular.request.body).toEqual({ motivo: 'Duplicado', version: 3 });
    const anularItem = servidorFalso.expectOne('/api/v1/items/11/anular/');
    expect(anularItem.request.body).toEqual({ motivo: 'Ya no se usa', version: 2 });
    const responder = servidorFalso.expectOne('/api/v1/items/11/responder/');
    expect(responder.request.body).toEqual({ respuesta: 'De 14 pulgadas', version: 4 });
    const editar = servidorFalso.expectOne('/api/v1/items/11/');
    expect(editar.request.method).toBe('PATCH');
    expect(editar.request.body).toEqual({ ...escrito, version: 5 });
    [anular, anularItem, responder, editar].forEach((solicitud) => solicitud.flush({}));
  });

  it('con una foto nueva, el ítem corregido viaja como formulario (HU02 CA1.5)', () => {
    pedidosApi.editarItem(11, escrito, 5, new Blob(['x'], { type: 'image/jpeg' })).subscribe();

    const editar = servidorFalso.expectOne('/api/v1/items/11/');
    const formulario = editar.request.body as FormData;
    expect(JSON.parse(formulario.get('pedido') as string).version).toBe(5);
    expect(formulario.get('foto')).toBeTruthy();
    editar.flush({});
  });

  it('entrega la línea de tiempo y el historial del ítem sin la envoltura (HU02 CA7.3)', () => {
    let cuantas = 0;
    pedidosApi.obtenerLineaDeTiempo('PED-2026-00041').subscribe((entradas) => (cuantas += entradas.length));
    pedidosApi.obtenerHistorialDelItem(11).subscribe((entradas) => (cuantas += entradas.length));

    servidorFalso.expectOne('/api/v1/pedidos/PED-2026-00041/historial/').flush({ results: [{}] });
    servidorFalso.expectOne('/api/v1/items/11/historial/').flush({ results: [{}, {}] });

    expect(cuantas).toBe(3);
  });

  it('junta las tres listas del formulario (HU02 CA1.1)', () => {
    let listas: ListasDelPedido | undefined;
    listasApi.listarListasDelPedido().subscribe((recibidas) => (listas = recibidas));

    for (const lista of ['unidades-medida', 'frentes-area', 'categorias-item']) {
      servidorFalso
        .expectOne((solicitud) => solicitud.url === `/api/v1/catalogos/${lista}/`)
        .flush(crearPagina([crearValorCatalogo()]));
    }

    expect(listas?.unidades.length).toBe(1);
    expect(listas?.categorias.length).toBe(1);
  });

  it('sugiere como mucho diez descripciones del catálogo (HU02 CA2.1)', () => {
    let cuantas = 0;
    listasApi.sugerirDescripciones('man').subscribe((sugerencias) => (cuantas = sugerencias.length));

    const pedido = servidorFalso.expectOne((solicitud) => solicitud.url === '/api/v1/catalogos/items/');
    expect(pedido.request.params.get('buscar')).toBe('man');
    pedido.flush(crearPagina(Array.from({ length: 14 }, (_, id) => crearValorCatalogo({ id }))));

    expect(cuantas).toBe(10);
  });
});
