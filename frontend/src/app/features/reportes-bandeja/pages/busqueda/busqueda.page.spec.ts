import { TestBed } from '@angular/core/testing';
import { provideNoopAnimations } from '@angular/platform-browser/animations';
import { ActivatedRoute, Router, convertToParamMap, provideRouter } from '@angular/router';
import { BehaviorSubject, of } from 'rxjs';

import { AutorizacionService } from '@core/autorizacion/autorizacion.service';
import { DescargaService } from '@core/http/descarga.service';
import { crearPagina, crearPedidoResumen } from '../../../../testing/fabricas';
import { BusquedaApiService } from '../../data-access/busqueda-api.service';
import { BusquedaPage } from './busqueda.page';

describe('BusquedaPage (W26, CU-09.3)', () => {
  let busquedaApi: jasmine.SpyObj<BusquedaApiService>;
  let autorizacion: jasmine.SpyObj<AutorizacionService>;
  const direccion = new BehaviorSubject(convertToParamMap({}));

  beforeEach(() => {
    busquedaApi = jasmine.createSpyObj<BusquedaApiService>('BusquedaApiService', [
      'buscarPedidos',
      'buscarDespachos',
      'buscarOrdenes',
      'buscarVehiculos',
      'exportarResultados',
    ]);
    busquedaApi.buscarPedidos.and.returnValue(of(crearPagina([crearPedidoResumen()])));
    busquedaApi.buscarDespachos.and.returnValue(of(crearPagina([])));
    busquedaApi.buscarOrdenes.and.returnValue(of(crearPagina([])));
    busquedaApi.buscarVehiculos.and.returnValue(of(crearPagina([])));
    busquedaApi.exportarResultados.and.returnValue(of({ nombre: 'pedidos.xlsx', contenido: new Blob() }));
    autorizacion = jasmine.createSpyObj<AutorizacionService>('AutorizacionService', ['puede']);
    autorizacion.puede.and.returnValue(true);
    TestBed.configureTestingModule({
      imports: [BusquedaPage],
      providers: [
        provideRouter([]),
        provideNoopAnimations(),
        { provide: ActivatedRoute, useValue: { queryParamMap: direccion } },
        { provide: BusquedaApiService, useValue: busquedaApi },
        { provide: AutorizacionService, useValue: autorizacion },
        {
          provide: DescargaService,
          useValue: jasmine.createSpyObj('DescargaService', ['guardarEnElEquipo']),
        },
      ],
    });
  });

  function montar(texto: string) {
    direccion.next(convertToParamMap({ q: texto }));
    const fixture = TestBed.createComponent(BusquedaPage);
    fixture.detectChanges();
    const elemento = fixture.nativeElement as HTMLElement;
    const grupo = (nombre: string) => elemento.querySelector<HTMLElement>(`[data-prueba="grupo-${nombre}"]`)!;
    return { fixture, elemento, grupo };
  }

  it('busca el texto en los cuatro grupos y dice cuáles no tienen resultados (HU09 CA3.1)', () => {
    const { elemento, grupo } = montar('perno');

    expect(elemento.textContent).toContain('Resultados para «perno»');
    expect(busquedaApi.buscarPedidos).toHaveBeenCalledWith({ buscar: 'perno', desde: '', hasta: '' }, 1);
    expect(busquedaApi.buscarVehiculos).toHaveBeenCalledWith('perno', 1);
    expect(grupo('pedidos').textContent).toContain('Pedidos (1)');
    expect(grupo('vehiculos').textContent).toContain('Pruebe con la placa completa.');
  });

  it('combina el texto con las fechas (HU09 CA3.1)', () => {
    const { elemento, fixture } = montar('perno');
    const desde = elemento.querySelector<HTMLInputElement>('[data-prueba="desde"]')!;
    desde.value = '2026-12-01';

    desde.dispatchEvent(new Event('change'));
    fixture.detectChanges();

    expect(busquedaApi.buscarOrdenes).toHaveBeenCalledWith(
      { buscar: 'perno', desde: '2026-12-01', hasta: '' },
      1,
    );
  });

  it('sin texto pide que se escriba algo y no consulta (HU09 CA3.1)', () => {
    const { elemento } = montar('');

    expect(elemento.textContent).toContain('Escriba un código');
    expect(busquedaApi.buscarPedidos).not.toHaveBeenCalled();
  });

  it('en el teléfono, el campo de la página lleva a la búsqueda (HU09 CA3.1)', () => {
    const { elemento } = montar('');
    const navegar = spyOn(TestBed.inject(Router), 'navigate').and.resolveTo(true);
    const campo = elemento.querySelector<HTMLInputElement>('input[name="texto"]')!;
    campo.value = ' bomba ';

    elemento.querySelector('form')!.dispatchEvent(new Event('submit'));

    expect(navegar).toHaveBeenCalledWith(['/buscar'], { queryParams: { q: 'bomba' } });
  });

  it('el Administrador exporta un grupo con los mismos filtros (HU10 CA3.1)', () => {
    const { grupo } = montar('perno');

    grupo('pedidos').querySelector<HTMLButtonElement>('[data-prueba="exportar"]')!.click();

    expect(busquedaApi.exportarResultados).toHaveBeenCalledWith('pedidos', {
      buscar: 'perno',
      desde: '',
      hasta: '',
    });
  });

  it('quien no puede exportar no ve el botón (HU10 CA3.1)', () => {
    autorizacion.puede.and.returnValue(false);

    const { elemento } = montar('perno');

    expect(elemento.querySelector('[data-prueba="exportar"]')).toBeNull();
  });
});
