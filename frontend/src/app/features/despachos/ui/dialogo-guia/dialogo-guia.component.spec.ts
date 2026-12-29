import { TestBed } from '@angular/core/testing';
import { MAT_DIALOG_DATA, MatDialogRef } from '@angular/material/dialog';
import { provideNoopAnimations } from '@angular/platform-browser/animations';

import { GuiaDeDespacho } from '@models/despacho.model';
import { estabilizar } from '../../../../testing/estabilizar';
import { crearGuia } from '../../../../testing/fabricas-despachos';
import { DialogoGuiaComponent } from './dialogo-guia.component';

describe('DialogoGuiaComponent (W17, CU-05.3)', () => {
  function leerGuia(guia: GuiaDeDespacho): string {
    TestBed.configureTestingModule({
      imports: [DialogoGuiaComponent],
      providers: [
        provideNoopAnimations(),
        { provide: MAT_DIALOG_DATA, useValue: { guia } },
        { provide: MatDialogRef, useValue: jasmine.createSpyObj('MatDialogRef', ['close']) },
      ],
    });
    const fixture = TestBed.createComponent(DialogoGuiaComponent);
    estabilizar(fixture);
    return fixture.nativeElement.textContent;
  }

  it('tiene el viaje, los ítems con su pedido, los equipos y las tres firmas (HU05 CA3.1)', () => {
    const texto = leerGuia(crearGuia());

    for (const dato of ['DES-2026-00089', 'VQX-903', 'Marco Espinoza', '15/12/2026', 'PED-2026-00141']) {
      expect(texto).withContext(dato).toContain(dato);
    }
    expect(texto).toContain('Compresora 2 HP (equipo)');
    expect(texto).toContain('Entrega (oficina)');
    expect(texto).toContain('Recibe (unidad minera)');
    expect(texto).not.toContain('ANULADO');
  });

  it('la de un despacho anulado lo dice bien visible (HU05 CA5.5)', () => {
    const texto = leerGuia(
      crearGuia({ estado: 'ANULADO', estado_nombre: 'Anulado', motivo_anulacion: 'Duplicado' }),
    );

    expect(texto).toContain('DESPACHO ANULADO');
    expect(texto).toContain('Duplicado');
  });
});
