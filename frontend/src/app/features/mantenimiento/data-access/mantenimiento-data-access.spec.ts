import { provideHttpClient } from '@angular/common/http';
import { HttpTestingController, provideHttpClientTesting } from '@angular/common/http/testing';
import { TestBed } from '@angular/core/testing';

import { API_URL } from '@core/http/api-url.token';
import { MantenimientoApiService } from './mantenimiento-api.service';

describe('MantenimientoApiService (rutas del módulo 7)', () => {
  let mantenimientoApi: MantenimientoApiService;
  let servidor: HttpTestingController;

  beforeEach(() => {
    TestBed.configureTestingModule({
      providers: [provideHttpClient(), provideHttpClientTesting(), { provide: API_URL, useValue: '/api/v1' }],
    });
    mantenimientoApi = TestBed.inject(MantenimientoApiService);
    servidor = TestBed.inject(HttpTestingController);
  });

  afterEach(() => servidor.verify());

  it('lista las órdenes con sus filtros (HU07 CA8.2)', () => {
    mantenimientoApi.listarOrdenes({ situacion: 'abiertas', estado: null, tipo_equipo: 2 }, 3).subscribe();

    servidor.expectOne('/api/v1/ordenes/?situacion=abiertas&tipo_equipo=2&page=3').flush({});
  });

  it('cada cambio envía la versión vista (HU07 CA2.1)', () => {
    mantenimientoApi
      .cambiarEtapaDeLaOrden('MAN-2026-00009', { evento: 'recoger_del_taller', responsable: 4 }, 3)
      .subscribe();
    mantenimientoApi
      .darDeBajaElEquipo(
        'MAN-2026-00009',
        { motivo: 'Sin reparación', responsable: 4, responsable_tercero: null },
        4,
      )
      .subscribe();

    const etapa = servidor.expectOne('/api/v1/ordenes/MAN-2026-00009/cambiar-etapa/');
    const baja = servidor.expectOne('/api/v1/ordenes/MAN-2026-00009/dar-de-baja/');
    expect(etapa.request.body.version).toBe(3);
    expect(baja.request.body.version).toBe(4);
    etapa.flush({});
    baja.flush({});
  });

  it('con foto, el reporte viaja como formulario (HU07 CA1.1)', () => {
    const falla = {
      equipo: 3,
      falla_observada: 'No arranca',
      posible_causa: null,
      fecha_falla: '2026-12-16',
      detiene_operacion: false,
    };

    mantenimientoApi.reportarFalla(falla, new Blob(['foto'])).subscribe();

    const pedido = servidor.expectOne({ method: 'POST', url: '/api/v1/ordenes/' });
    const cuerpo = pedido.request.body as FormData;
    expect(cuerpo.get('detiene_operacion')).toBe('false');
    expect(cuerpo.has('posible_causa')).toBeFalse();
    pedido.flush({});
  });

  it('pide la ubicación, el historial del equipo y los tiempos (HU07 CA7.1, CA8.1, CA8.3)', () => {
    mantenimientoApi.listarUbicacionDeLosEquipos().subscribe();
    mantenimientoApi.listarOrdenesDelEquipo(3).subscribe();
    mantenimientoApi.obtenerTiemposDeLaOrden('MAN-2026-00009').subscribe();

    servidor.expectOne('/api/v1/equipos/ubicacion/').flush({ results: [] });
    servidor.expectOne('/api/v1/equipos/3/historial/').flush({ results: [] });
    servidor.expectOne('/api/v1/ordenes/MAN-2026-00009/tiempos/').flush({});
  });
});
