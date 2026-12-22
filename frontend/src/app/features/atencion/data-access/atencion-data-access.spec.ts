import { provideHttpClient } from '@angular/common/http';
import { HttpTestingController, provideHttpClientTesting } from '@angular/common/http/testing';
import { TestBed } from '@angular/core/testing';

import { API_URL } from '@core/http/api-url.token';
import { AtencionApiService } from './atencion-api.service';

describe('AtencionApiService (rutas del D08 §6)', () => {
  let atencionApi: AtencionApiService;
  let servidor: HttpTestingController;

  beforeEach(() => {
    TestBed.configureTestingModule({
      providers: [provideHttpClient(), provideHttpClientTesting(), { provide: API_URL, useValue: '/api/v1' }],
    });
    atencionApi = TestBed.inject(AtencionApiService);
    servidor = TestBed.inject(HttpTestingController);
  });

  afterEach(() => servidor.verify());

  it('pide la bandeja y registra la lectura (HU03 CA1.1, CA2.1)', () => {
    atencionApi.listarPendientesDeLaBandeja().subscribe();
    atencionApi.registrarLecturaDelPedido('PED-2026-00041').subscribe();

    servidor.expectOne({ method: 'GET', url: '/api/v1/pedidos/bandeja/' }).flush({});
    servidor.expectOne({ method: 'POST', url: '/api/v1/pedidos/PED-2026-00041/leido/' }).flush({});
  });

  it('cada acción sobre un ítem envía la versión vista (HU04 CA1.8)', () => {
    atencionApi.decidirAtencionDelItem(11, { opcion: 'STOCK', responsables: [4] }, 2).subscribe();
    atencionApi.asignarResponsablesAlItem(11, [4, 7], 3).subscribe();
    atencionApi
      .marcarItemComoComprado(11, { fecha_hora_compra: null, proveedor: 'Ferretería' }, 4)
      .subscribe();
    atencionApi.revertirDecisionDelItem(11, 'Me equivoqué', 5).subscribe();
    atencionApi.reevaluarItemNoEnviado(11, 'Ya hay stock', 6).subscribe();

    const cuerpos = ['decidir', 'asignar', 'marcar-comprado', 'revertir', 'reevaluar'].map((accion) => {
      const pedido = servidor.expectOne(`/api/v1/items/11/${accion}/`);
      pedido.flush({});
      return pedido.request.body as { version: number };
    });
    expect(cuerpos.map((cuerpo) => cuerpo.version)).toEqual([2, 3, 4, 5, 6]);
  });

  it('pide mis encargos, los proveedores y las personas de la oficina (HU04 CA2.4, CA3.3)', () => {
    atencionApi.listarItemsAtendidos({ mis_encargos: true }, 2).subscribe();
    atencionApi.listarProveedoresUsados().subscribe();
    atencionApi.listarPersonasDeOficina().subscribe();

    servidor.expectOne('/api/v1/items/?mis_encargos=1&page=2').flush({});
    servidor.expectOne('/api/v1/items/proveedores/').flush([]);
    servidor.expectOne('/api/v1/usuarios/opciones/?rol=OFICINA').flush([]);
  });
});
