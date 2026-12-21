import { TestBed } from '@angular/core/testing';
import { MAT_DIALOG_DATA } from '@angular/material/dialog';

import { crearEvento } from '../../../../testing/fabricas';
import { DialogoEventoComponent } from './dialogo-evento.component';

describe('DialogoEventoComponent (CU-09.4)', () => {
  it('muestra quién, a qué se refiere y lo anterior y lo nuevo (HU09 CA4.2)', () => {
    const evento = crearEvento({
      accion: 'MODIFICAR',
      cambios: [{ campo: 'cargo', anterior: null, nuevo: 'Jefa de compras' }],
    });
    TestBed.configureTestingModule({
      imports: [DialogoEventoComponent],
      providers: [{ provide: MAT_DIALOG_DATA, useValue: evento }],
    });

    const fixture = TestBed.createComponent(DialogoEventoComponent);
    fixture.detectChanges();

    const texto = (fixture.nativeElement as HTMLElement).textContent;
    expect(texto).toContain('Ada Prueba');
    expect(texto).toContain('jperez');
    expect(texto).toContain('Jefa de compras');
  });
});
