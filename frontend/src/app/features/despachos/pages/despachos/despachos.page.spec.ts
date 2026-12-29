import { TestBed } from '@angular/core/testing';
import { provideNoopAnimations } from '@angular/platform-browser/animations';
import { provideRouter } from '@angular/router';
import { of } from 'rxjs';

import { SesionService } from '@core/sesion/sesion.service';
import { Rol } from '@models/rol.model';
import { estabilizar } from '../../../../testing/estabilizar';
import { crearPagina, crearUsuarioConPerfil } from '../../../../testing/fabricas';
import { crearDespachoResumen } from '../../../../testing/fabricas-despachos';
import { DespachosApiService } from '../../data-access/despachos-api.service';
import { DespachosPage } from './despachos.page';

describe('DespachosPage (W15, CU-05.2)', () => {
  let despachosApi: jasmine.SpyObj<DespachosApiService>;

  beforeEach(() => {
    despachosApi = jasmine.createSpyObj<DespachosApiService>('DespachosApiService', ['listarDespachos']);
    despachosApi.listarDespachos.and.returnValue(
      of(crearPagina([crearDespachoResumen({ cantidad_items: 8, cantidad_equipos: 2 })])),
    );
    TestBed.configureTestingModule({
      imports: [DespachosPage],
      providers: [
        provideNoopAnimations(),
        provideRouter([]),
        { provide: DespachosApiService, useValue: despachosApi },
      ],
    });
  });

  function montar(rol: Rol) {
    TestBed.inject(SesionService).guardarUsuario(crearUsuarioConPerfil(rol));
    const fixture = TestBed.createComponent(DespachosPage);
    estabilizar(fixture);
    return fixture;
  }

  it('muestra cada viaje con su código, su carga y su estado (HU05 CA2.1)', () => {
    const texto: string = montar('OFICINA').nativeElement.textContent;

    expect(texto).toContain('DES-2026-00089');
    expect(texto).toContain('Oficina → Unidad minera');
    expect(texto).toContain('8 ítems · 2 equipos');
    expect(texto).toContain('En tránsito');
  });

  it('filtra por el estado elegido (HU05 CA5.3)', () => {
    const fixture = montar('OFICINA');
    const botones: HTMLButtonElement[] = Array.from(fixture.nativeElement.querySelectorAll('button'));

    botones.find((boton) => boton.textContent?.includes('Anulados'))!.click();

    expect(despachosApi.listarDespachos.calls.mostRecent().args[0].estado).toBe('ANULADO');
  });

  it('la oficina y la unidad minera registran despachos; el Administrador solo consulta (HU05 CA2.6)', () => {
    const fixture = montar('UNIDAD_MINERA');
    expect(fixture.nativeElement.querySelector('[data-prueba="nuevo"]')).not.toBeNull();

    TestBed.inject(SesionService).guardarUsuario(crearUsuarioConPerfil('ADMINISTRADOR'));
    estabilizar(fixture);

    expect(fixture.nativeElement.querySelector('[data-prueba="nuevo"]')).toBeNull();
  });
});
