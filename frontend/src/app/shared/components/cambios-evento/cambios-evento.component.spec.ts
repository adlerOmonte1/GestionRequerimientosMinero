import { TestBed } from '@angular/core/testing';

import { CambiosEventoComponent } from './cambios-evento.component';

describe('CambiosEventoComponent (CU-09.4)', () => {
  it('muestra por cada dato el valor anterior y el nuevo, con sus nombres (HU09 CA4.2)', () => {
    const fixture = TestBed.createComponent(CambiosEventoComponent);
    fixture.componentRef.setInput('cambios', [{ campo: 'is_active', anterior: true, nuevo: false }]);

    fixture.detectChanges();

    const fila = fixture.nativeElement.querySelector('[data-prueba="cambio"]') as HTMLElement;
    expect(fila.textContent).toContain('Activo');
    expect(fila.querySelector('[data-prueba="antes"]')?.textContent).toBe('Sí');
    expect(fila.querySelector('[data-prueba="despues"]')?.textContent).toBe('No');
  });
});
