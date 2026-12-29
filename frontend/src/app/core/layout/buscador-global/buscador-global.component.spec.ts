import { TestBed } from '@angular/core/testing';
import { Router, provideRouter } from '@angular/router';

import { BuscadorGlobalComponent } from './buscador-global.component';

describe('BuscadorGlobalComponent (W26)', () => {
  function montar() {
    TestBed.configureTestingModule({ imports: [BuscadorGlobalComponent], providers: [provideRouter([])] });
    const fixture = TestBed.createComponent(BuscadorGlobalComponent);
    fixture.detectChanges();
    const elemento = fixture.nativeElement as HTMLElement;
    const campo = elemento.querySelector('input')!;
    const formulario = elemento.querySelector('form')!;
    const navegar = spyOn(TestBed.inject(Router), 'navigate').and.resolveTo(true);
    return { fixture, campo, formulario, navegar };
  }

  it('lleva a la búsqueda con lo escrito, sin espacios de más (HU09 CA3.1)', () => {
    const { campo, formulario, navegar } = montar();
    campo.value = '  DES-2026-00089 ';

    formulario.dispatchEvent(new Event('submit'));

    expect(navegar).toHaveBeenCalledWith(['/buscar'], { queryParams: { q: 'DES-2026-00089' } });
  });

  it('con el campo vacío no navega (HU09 CA3.1)', () => {
    const { formulario, navegar } = montar();

    formulario.dispatchEvent(new Event('submit'));

    expect(navegar).not.toHaveBeenCalled();
  });

  it('«Ctrl K» enfoca el campo y otra tecla no', () => {
    const { campo } = montar();
    const enfocar = spyOn(campo, 'focus');

    document.dispatchEvent(new KeyboardEvent('keydown', { key: 'k' }));
    document.dispatchEvent(new KeyboardEvent('keydown', { key: 'k', ctrlKey: true }));

    expect(enfocar).toHaveBeenCalledTimes(1);
  });
});
