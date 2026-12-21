import { Clipboard } from '@angular/cdk/clipboard';
import { TestBed } from '@angular/core/testing';
import { MAT_DIALOG_DATA } from '@angular/material/dialog';

import { crearUsuarioResumen } from '../../../testing/fabricas';
import { DatosClaveTemporal, DialogoClaveTemporalComponent } from './dialogo-clave-temporal.component';

describe('DialogoClaveTemporalComponent (CU-01.2 CA2.1, CU-01.3 CA3.4)', () => {
  it('muestra la clave temporal con el nombre de la persona y la copia', () => {
    const contenidoDelDialogo: DatosClaveTemporal = {
      resultado: { usuario: crearUsuarioResumen(), clave_temporal: 'k7Hq9TzWb4Xe' },
      motivo: 'restablecimiento',
    };
    const portapapeles = jasmine.createSpyObj<Clipboard>('Clipboard', ['copy']);
    portapapeles.copy.and.returnValue(true);
    TestBed.configureTestingModule({
      imports: [DialogoClaveTemporalComponent],
      providers: [
        { provide: MAT_DIALOG_DATA, useValue: contenidoDelDialogo },
        { provide: Clipboard, useValue: portapapeles },
      ],
    });
    const fixture = TestBed.createComponent(DialogoClaveTemporalComponent);
    fixture.detectChanges();
    const texto = (fixture.nativeElement as HTMLElement).textContent ?? '';

    fixture.componentInstance.copiar();
    fixture.detectChanges();

    expect(texto).toContain('Contraseña restablecida');
    expect(texto).toContain('Juan Pérez');
    expect(fixture.nativeElement.querySelector('[data-prueba="clave-temporal"]').textContent).toBe(
      'k7Hq9TzWb4Xe',
    );
    expect(portapapeles.copy).toHaveBeenCalledWith('k7Hq9TzWb4Xe');
    expect(fixture.nativeElement.textContent).toContain('Copiada');
  });
});
