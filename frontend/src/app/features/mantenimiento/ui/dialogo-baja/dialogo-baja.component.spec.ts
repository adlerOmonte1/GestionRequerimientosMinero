import { TestBed } from '@angular/core/testing';
import { MAT_DIALOG_DATA, MatDialogRef } from '@angular/material/dialog';
import { provideNoopAnimations } from '@angular/platform-browser/animations';
import { of } from 'rxjs';

import { estabilizar } from '../../../../testing/estabilizar';
import { DialogoBajaComponent } from './dialogo-baja.component';

describe('DialogoBajaComponent (CU-07.6)', () => {
  it('exige el motivo y un responsable antes de dar de baja (HU07 CA6.1, CA6.2)', () => {
    const guardar = jasmine.createSpy('guardar').and.returnValue(of({}));
    TestBed.configureTestingModule({
      imports: [DialogoBajaComponent],
      providers: [
        provideNoopAnimations(),
        {
          provide: MAT_DIALOG_DATA,
          useValue: { titulo: 'Dar de baja', aviso: 'Se cierra', personas: [], guardar },
        },
        { provide: MatDialogRef, useValue: jasmine.createSpyObj('MatDialogRef', ['close']) },
      ],
    });
    const fixture = TestBed.createComponent(DialogoBajaComponent);
    estabilizar(fixture);
    const raiz = fixture.nativeElement as HTMLElement;
    const escribir = (prueba: string, texto: string) => {
      const campo = raiz.querySelector<HTMLInputElement>(`[data-prueba="${prueba}"]`)!;
      campo.value = texto;
      campo.dispatchEvent(new Event('input'));
      estabilizar(fixture);
    };
    const darDeBaja = () => raiz.querySelector<HTMLButtonElement>('[data-prueba="guardar"]')!.click();

    darDeBaja();
    expect(guardar).not.toHaveBeenCalled();
    escribir('motivo', 'Sin reparación');
    escribir('tercero', 'Juan');
    darDeBaja();

    expect(guardar).toHaveBeenCalledOnceWith({
      motivo: 'Sin reparación',
      responsable: null,
      responsable_tercero: 'Juan',
    });
  });
});
