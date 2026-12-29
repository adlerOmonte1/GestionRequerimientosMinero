import { TestBed } from '@angular/core/testing';
import { provideNoopAnimations } from '@angular/platform-browser/animations';
import { provideRouter } from '@angular/router';
import { of } from 'rxjs';

import { estabilizar } from '../../../../testing/estabilizar';
import { crearPagina } from '../../../../testing/fabricas';
import { crearDespachoResumen, crearLinea } from '../../../../testing/fabricas-despachos';
import { DespachosApiService } from '../../data-access/despachos-api.service';
import { RecepcionPage } from './recepcion.page';

describe('RecepcionPage (W19, CU-06.1)', () => {
  let despachosApi: jasmine.SpyObj<DespachosApiService>;

  beforeEach(() => {
    despachosApi = jasmine.createSpyObj<DespachosApiService>('DespachosApiService', [
      'listarDespachosEnCamino',
      'listarDespachos',
    ]);
    const recibido = crearDespachoResumen({
      codigo: 'DES-2026-00080',
      estado: 'RECIBIDO',
      fecha_hora_llegada: '2026-12-11T10:20:00-05:00',
      lineas: [
        crearLinea({
          descripcion: 'Guantes de cuero',
          unidad: 'par',
          cantidad_enviada: '6.000',
          cantidad_recibida: '4.000',
          estado_recepcion: 'FALTANTE',
          recibido_por: 'Felix Verde',
        }),
      ],
    });
    despachosApi.listarDespachosEnCamino.and.returnValue(of([crearDespachoResumen()]));
    despachosApi.listarDespachos.and.returnValue(of(crearPagina([recibido])));
    TestBed.configureTestingModule({
      imports: [RecepcionPage],
      providers: [
        provideNoopAnimations(),
        provideRouter([]),
        { provide: DespachosApiService, useValue: despachosApi },
      ],
    });
  });

  function leerPantalla(): string {
    const fixture = TestBed.createComponent(RecepcionPage);
    estabilizar(fixture);
    return fixture.nativeElement.textContent;
  }

  it('muestra lo que viene en camino a la mina con su carga (HU06 CA1.1)', () => {
    const texto = leerPantalla();

    expect(texto).toContain('DES-2026-00089 · Volquete VQX-903');
    expect(texto).toContain('salió el 15/12 a las 05:10 · 9 bultos');
    expect(texto).toContain('Abrazadera 1/2" × 6');
    expect(despachosApi.listarDespachosEnCamino).toHaveBeenCalledWith('HACIA_MINA');
  });

  it('de lo recibido dice quién, cuándo y qué faltó (HU06 CA2.1)', () => {
    const texto = leerPantalla();

    expect(texto).toContain('Recibido el 11/12 10:20 por Felix Verde');
    expect(texto).toContain('1 faltante: Guantes de cuero (2 par)');
    expect(texto).toContain('Recibido con observación');
  });
});
