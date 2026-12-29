import { TestBed } from '@angular/core/testing';
import { provideNoopAnimations } from '@angular/platform-browser/animations';
import { provideRouter } from '@angular/router';
import { of } from 'rxjs';

import { DialogosService } from '@core/dialogos/dialogos.service';
import { SesionService } from '@core/sesion/sesion.service';
import { Rol } from '@models/rol.model';
import { estabilizar } from '../../../../testing/estabilizar';
import { crearUsuarioConPerfil } from '../../../../testing/fabricas';
import { crearOrdenDetalle, crearOrdenResumen } from '../../../../testing/fabricas-mantenimiento';
import { MantenimientoApiService } from '../../data-access/mantenimiento-api.service';
import { DetalleOrdenPage } from './detalle-orden.page';

describe('DetalleOrdenPage (W24, CU-07.2 a CU-07.7)', () => {
  let mantenimientoApi: jasmine.SpyObj<MantenimientoApiService>;
  let dialogos: jasmine.SpyObj<DialogosService>;

  beforeEach(() => {
    mantenimientoApi = jasmine.createSpyObj<MantenimientoApiService>('MantenimientoApiService', [
      'obtenerOrden',
      'obtenerTiemposDeLaOrden',
      'listarOrdenesDelEquipo',
      'listarPosiblesResponsables',
      'listarTalleres',
    ]);
    mantenimientoApi.obtenerOrden.and.returnValue(of(crearOrdenDetalle()));
    mantenimientoApi.obtenerTiemposDeLaOrden.and.returnValue(
      of({
        total_segundos: 3_600,
        en_curso: true,
        etapas: [{ etapa: 'TALLER', segundos: 3_600, en_curso: true }],
      }),
    );
    mantenimientoApi.listarOrdenesDelEquipo.and.returnValue(of([crearOrdenResumen()]));
    mantenimientoApi.listarPosiblesResponsables.and.returnValue(of([]));
    dialogos = jasmine.createSpyObj<DialogosService>('DialogosService', ['abrirDialogo']);
    dialogos.abrirDialogo.and.returnValue(of(undefined));
    TestBed.configureTestingModule({
      imports: [DetalleOrdenPage],
      providers: [
        provideNoopAnimations(),
        provideRouter([]),
        { provide: MantenimientoApiService, useValue: mantenimientoApi },
        { provide: DialogosService, useValue: dialogos },
      ],
    });
  });

  function montar(rol: Rol) {
    TestBed.inject(SesionService).guardarUsuario(crearUsuarioConPerfil(rol));
    const fixture = TestBed.createComponent(DetalleOrdenPage);
    fixture.componentRef.setInput('codigo', 'MAN-2026-00009');
    estabilizar(fixture);
    return fixture;
  }

  it('la oficina ve los datos, los tiempos, el historial y los botones (HU07 CA2.5, CA7.2)', () => {
    const fixture = montar('OFICINA');
    const texto: string = fixture.nativeElement.textContent;

    expect(texto).toContain('reportado por Felix Verde');
    expect(texto).toContain('Bobinados Huánuco');
    expect(texto).toContain('en curso');
    expect(texto).toContain('Recoger del taller');
    expect(texto).toContain('Dar de baja');
  });

  it('la unidad minera no pide los tiempos (HU07 CA7.1)', () => {
    mantenimientoApi.obtenerOrden.and.returnValue(of(crearOrdenDetalle({ acciones: [] })));

    montar('UNIDAD_MINERA');

    expect(mantenimientoApi.obtenerTiemposDeLaOrden).not.toHaveBeenCalled();
  });

  it('al cerrar el diálogo de baja vuelve a pedir la orden (HU07 CA6.1)', () => {
    const fixture = montar('OFICINA');

    fixture.nativeElement.querySelector('[data-prueba="dar_de_baja"]').click();

    expect(dialogos.abrirDialogo).toHaveBeenCalled();
    expect(mantenimientoApi.obtenerOrden).toHaveBeenCalledTimes(2);
  });
});
