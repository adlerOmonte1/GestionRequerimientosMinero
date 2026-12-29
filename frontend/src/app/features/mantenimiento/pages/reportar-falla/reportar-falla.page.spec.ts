import { TestBed } from '@angular/core/testing';
import { provideNoopAnimations } from '@angular/platform-browser/animations';
import { Router, provideRouter } from '@angular/router';
import { of } from 'rxjs';

import { DialogosService } from '@core/dialogos/dialogos.service';
import { NotificacionService } from '@core/notificacion/notificacion.service';
import { estabilizar } from '../../../../testing/estabilizar';
import { crearEquipo, crearOrdenDetalle } from '../../../../testing/fabricas-mantenimiento';
import { MantenimientoApiService } from '../../data-access/mantenimiento-api.service';
import { ReportarFallaPage } from './reportar-falla.page';

describe('ReportarFallaPage (W23, CU-07.1)', () => {
  let mantenimientoApi: jasmine.SpyObj<MantenimientoApiService>;
  let dialogos: jasmine.SpyObj<DialogosService>;
  let notificacion: jasmine.SpyObj<NotificacionService>;

  beforeEach(() => {
    mantenimientoApi = jasmine.createSpyObj<MantenimientoApiService>('MantenimientoApiService', [
      'listarEquiposActivos',
      'listarTiposDeEquipo',
      'reportarFalla',
      'registrarEquipo',
    ]);
    mantenimientoApi.listarEquiposActivos.and.returnValue(of([crearEquipo()]));
    mantenimientoApi.listarTiposDeEquipo.and.returnValue(of([]));
    mantenimientoApi.reportarFalla.and.returnValue(of(crearOrdenDetalle()));
    dialogos = jasmine.createSpyObj<DialogosService>('DialogosService', ['abrirDialogo']);
    notificacion = jasmine.createSpyObj<NotificacionService>('NotificacionService', [
      'mostrarError',
      'mostrarExito',
    ]);
    TestBed.configureTestingModule({
      imports: [ReportarFallaPage],
      providers: [
        provideNoopAnimations(),
        provideRouter([]),
        { provide: MantenimientoApiService, useValue: mantenimientoApi },
        { provide: DialogosService, useValue: dialogos },
        { provide: NotificacionService, useValue: notificacion },
      ],
    });
  });

  function montar() {
    const fixture = TestBed.createComponent(ReportarFallaPage);
    estabilizar(fixture);
    const raiz = fixture.nativeElement as HTMLElement;
    const escribir = (prueba: string, texto: string) => {
      const campo = raiz.querySelector<HTMLInputElement>(`[data-prueba="${prueba}"]`)!;
      campo.value = texto;
      campo.dispatchEvent(new Event('input'));
    };
    const tocar = (prueba: string) => {
      raiz.querySelector<HTMLButtonElement>(`[data-prueba="${prueba}"]`)!.click();
      estabilizar(fixture);
    };
    return { fixture, raiz, escribir, tocar };
  }

  it('sin equipo, falla y si detiene la operación no se envía (HU07 CA1.1)', () => {
    const { raiz, tocar } = montar();

    tocar('enviar');

    expect(mantenimientoApi.reportarFalla).not.toHaveBeenCalled();
    expect(raiz.textContent).toContain('Indique si detiene la operación');
    expect(notificacion.mostrarError).toHaveBeenCalled();
  });

  it('el equipo registrado en el momento queda elegido y se reporta (HU07 CA1.2)', async () => {
    dialogos.abrirDialogo.and.returnValue(of(crearEquipo({ id: 8, nombre: 'Bomba 2"' })));
    const navegar = spyOn(TestBed.inject(Router), 'navigate').and.resolveTo(true);
    const { escribir, tocar } = montar();

    tocar('equipo-nuevo');
    escribir('falla', ' No arranca ');
    tocar('segmento-true');
    tocar('enviar');

    const [falla, foto] = mantenimientoApi.reportarFalla.calls.mostRecent().args;
    expect(falla.equipo).toBe(8);
    expect(falla.falla_observada).toBe('No arranca');
    expect(falla.detiene_operacion).toBeTrue();
    expect(foto).toBeNull();
    expect(navegar).toHaveBeenCalledWith(['/mantenimiento', 'MAN-2026-00009']);
  });
});
