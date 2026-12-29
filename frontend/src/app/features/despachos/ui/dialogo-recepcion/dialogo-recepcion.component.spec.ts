import { TestBed } from '@angular/core/testing';
import { MAT_DIALOG_DATA, MatDialogRef } from '@angular/material/dialog';
import { provideNoopAnimations } from '@angular/platform-browser/animations';
import { of } from 'rxjs';

import { estabilizar } from '../../../../testing/estabilizar';
import { crearDespachoDetalle, crearLinea, crearLineaDeEquipo } from '../../../../testing/fabricas-despachos';
import { DialogoRecepcionComponent } from './dialogo-recepcion.component';

describe('DialogoRecepcionComponent (W20, CU-06.1)', () => {
  let guardar: jasmine.Spy;

  beforeEach(() => {
    guardar = jasmine.createSpy('guardar').and.returnValue(of(crearDespachoDetalle()));
    const despacho = crearDespachoDetalle({
      lineas: [crearLinea({ cantidad_enviada: '10.000' }), crearLineaDeEquipo()],
    });
    TestBed.configureTestingModule({
      imports: [DialogoRecepcionComponent],
      providers: [
        provideNoopAnimations(),
        { provide: MAT_DIALOG_DATA, useValue: { titulo: 'Confirmar la recepción', despacho, guardar } },
        { provide: MatDialogRef, useValue: jasmine.createSpyObj('MatDialogRef', ['close']) },
      ],
    });
  });

  function montar() {
    const fixture = TestBed.createComponent(DialogoRecepcionComponent);
    estabilizar(fixture);
    return fixture;
  }

  function buscar<T extends HTMLElement>(fixture: ReturnType<typeof montar>, prueba: string): T {
    return fixture.nativeElement.querySelector(`[data-prueba="${prueba}"]`);
  }

  function escribirRecibido(fixture: ReturnType<typeof montar>, cantidad: string): void {
    const campo = buscar<HTMLInputElement>(fixture, 'recibido-11');
    campo.value = cantidad;
    campo.dispatchEvent(new Event('input'));
    estabilizar(fixture);
  }

  function elegirEstado(fixture: ReturnType<typeof montar>, estado: string): void {
    const lista = buscar<HTMLSelectElement>(fixture, 'estado-11');
    lista.value = estado;
    lista.dispatchEvent(new Event('change'));
    estabilizar(fixture);
  }

  function confirmar(fixture: ReturnType<typeof montar>): void {
    buscar(fixture, 'guardar').click();
    estabilizar(fixture);
  }

  it('si llegó completo, se confirma todo de una vez, con sus equipos (HU06 CA1.2)', () => {
    const fixture = montar();

    confirmar(fixture);

    expect(guardar).toHaveBeenCalledWith([
      { detalle: 11, cantidad_recibida: '10', estado_recepcion: 'CONFORME', comentario: null },
      { detalle: 12, cantidad_recibida: '1', estado_recepcion: 'CONFORME', comentario: null },
    ]);
  });

  it('menos cantidad que la enviada queda como faltante (HU06 CA1.3)', () => {
    const fixture = montar();

    escribirRecibido(fixture, '7');
    confirmar(fixture);

    expect(guardar.calls.mostRecent().args[0][0].estado_recepcion).toBe('FALTANTE');
  });

  it('no acepta recibir más de lo enviado (HU06 CA1.4)', () => {
    const fixture = montar();

    escribirRecibido(fixture, '11');
    confirmar(fixture);

    expect(fixture.nativeElement.textContent).toContain('va de 0 a 10');
    expect(guardar).not.toHaveBeenCalled();
  });

  it('lo dañado se explica antes de guardar (HU06 CA1.5)', () => {
    const fixture = montar();

    elegirEstado(fixture, 'DANADO');
    confirmar(fixture);

    expect(fixture.nativeElement.textContent).toContain('Escriba qué pasó');
    expect(guardar).not.toHaveBeenCalled();
  });
});
