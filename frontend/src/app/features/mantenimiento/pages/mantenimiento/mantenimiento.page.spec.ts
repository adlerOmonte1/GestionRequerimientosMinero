import { TestBed } from '@angular/core/testing';
import { provideNoopAnimations } from '@angular/platform-browser/animations';
import { provideRouter } from '@angular/router';
import { of } from 'rxjs';

import { SesionService } from '@core/sesion/sesion.service';
import { Rol } from '@models/rol.model';
import { estabilizar } from '../../../../testing/estabilizar';
import { crearPagina, crearUsuarioConPerfil } from '../../../../testing/fabricas';
import { crearOrdenResumen, crearUbicacion } from '../../../../testing/fabricas-mantenimiento';
import { MantenimientoApiService } from '../../data-access/mantenimiento-api.service';
import { MantenimientoPage } from './mantenimiento.page';

describe('MantenimientoPage (W22, CU-07.8)', () => {
  let mantenimientoApi: jasmine.SpyObj<MantenimientoApiService>;

  beforeEach(() => {
    mantenimientoApi = jasmine.createSpyObj<MantenimientoApiService>('MantenimientoApiService', [
      'listarOrdenes',
      'listarUbicacionDeLosEquipos',
      'listarTiposDeEquipo',
    ]);
    mantenimientoApi.listarOrdenes.and.returnValue(of(crearPagina([crearOrdenResumen()])));
    mantenimientoApi.listarUbicacionDeLosEquipos.and.returnValue(of([crearUbicacion()]));
    mantenimientoApi.listarTiposDeEquipo.and.returnValue(of([]));
    TestBed.configureTestingModule({
      imports: [MantenimientoPage],
      providers: [
        provideNoopAnimations(),
        provideRouter([]),
        { provide: MantenimientoApiService, useValue: mantenimientoApi },
      ],
    });
  });

  function montar(rol: Rol) {
    TestBed.inject(SesionService).guardarUsuario(crearUsuarioConPerfil(rol));
    const fixture = TestBed.createComponent(MantenimientoPage);
    estabilizar(fixture);
    return fixture;
  }

  it('muestra las órdenes abiertas con su tiempo fuera de operación (HU07 CA8.1)', () => {
    const texto: string = montar('OFICINA').nativeElement.textContent;

    expect(texto).toContain('MAN-2026-00009');
    expect(texto).toContain('11 d 4 h');
    expect(texto).toContain('En el taller');
    expect(mantenimientoApi.listarOrdenes.calls.mostRecent().args[0].situacion).toBe('abiertas');
  });

  it('al tocar una etapa filtra por su estado, y al tocarla otra vez lo quita (HU07 CA8.2)', () => {
    const fixture = montar('OFICINA');
    const tarjeta: HTMLButtonElement = fixture.nativeElement.querySelector('[data-prueba="EN_TALLER"]');

    tarjeta.click();
    expect(mantenimientoApi.listarOrdenes.calls.mostRecent().args[0].estado).toBe('EN_TALLER');
    estabilizar(fixture);
    tarjeta.click();

    expect(mantenimientoApi.listarOrdenes.calls.mostRecent().args[0].estado).toBeNull();
  });

  it('solo la unidad minera reporta fallas (HU07 CA1.1)', () => {
    const deLaMina = montar('UNIDAD_MINERA');
    expect(deLaMina.nativeElement.querySelector('[data-prueba="reportar"]')).not.toBeNull();

    TestBed.inject(SesionService).guardarUsuario(crearUsuarioConPerfil('OFICINA'));
    estabilizar(deLaMina);
    expect(deLaMina.nativeElement.querySelector('[data-prueba="reportar"]')).toBeNull();
  });
});
