import { ComponentFixture, TestBed } from '@angular/core/testing';

import { EtiquetaEstadoComponent } from './etiqueta-estado.component';

describe('EtiquetaEstadoComponent', () => {
  let fixture: ComponentFixture<EtiquetaEstadoComponent>;

  beforeEach(() => {
    fixture = TestBed.createComponent(EtiquetaEstadoComponent);
  });

  function texto(estado: string): string {
    fixture.componentRef.setInput('estado', estado);
    fixture.detectChanges();
    return (fixture.nativeElement as HTMLElement).textContent?.trim() ?? '';
  }

  it('escribe el estado con palabras: el color nunca es la única señal', () => {
    expect(texto('ACTIVO')).toBe('Activo');
    expect(texto('INACTIVO')).toBe('Inactivo');
  });

  it('un estado que aún no conoce se muestra tal cual, en gris', () => {
    expect(texto('EN_TALLER')).toBe('EN_TALLER');
    expect((fixture.nativeElement as HTMLElement).querySelector('.gris')).not.toBeNull();
  });
});
