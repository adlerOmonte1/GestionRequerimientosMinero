import { TestBed } from '@angular/core/testing';
import { MAT_DIALOG_DATA, MatDialogRef } from '@angular/material/dialog';
import { provideNoopAnimations } from '@angular/platform-browser/animations';
import { of } from 'rxjs';

import { estabilizar } from '../../../../testing/estabilizar';
import { DialogoCompraComponent } from './dialogo-compra.component';

describe('DialogoCompraComponent (W12, CU-04.3)', () => {
  let guardar: jasmine.Spy;

  function montar() {
    guardar = jasmine.createSpy('guardar').and.returnValue(of({}));
    const contenido = {
      titulo: 'Marcar como comprado',
      subtitulo: 'Manguera · 3 metro',
      proveedores: ['Ferretería Central'],
      ahora: '2026-12-15T10:40',
      guardar,
    };
    TestBed.configureTestingModule({
      imports: [DialogoCompraComponent],
      providers: [
        provideNoopAnimations(),
        { provide: MAT_DIALOG_DATA, useValue: contenido },
        { provide: MatDialogRef, useValue: jasmine.createSpyObj('MatDialogRef', ['close']) },
      ],
    });
    const fixture = TestBed.createComponent(DialogoCompraComponent);
    estabilizar(fixture);
    const raiz = fixture.nativeElement as HTMLElement;
    const escribir = (prueba: string, texto: string) => {
      const campo = raiz.querySelector<HTMLInputElement>(`[data-prueba="${prueba}"]`)!;
      campo.value = texto;
      campo.dispatchEvent(new Event('input'));
      estabilizar(fixture);
    };
    const marcar = () => raiz.querySelector<HTMLButtonElement>('[data-prueba="guardar"]')!.click();
    return { escribir, marcar };
  }

  it('sin tocar la fecha la pone el servidor (HU04 CA3.1)', () => {
    const { marcar } = montar();

    marcar();

    expect(guardar).toHaveBeenCalledOnceWith({ fecha_hora_compra: null, proveedor: null });
  });

  it('envía la fecha corregida en hora de Lima y el proveedor (HU04 CA3.2, CA3.3)', () => {
    const { escribir, marcar } = montar();

    escribir('fecha', '2026-12-14T16:00');
    escribir('proveedor', ' Ferretería Central ');
    marcar();

    expect(guardar).toHaveBeenCalledOnceWith({
      fecha_hora_compra: '2026-12-14T16:00:00-05:00',
      proveedor: 'Ferretería Central',
    });
  });
});
