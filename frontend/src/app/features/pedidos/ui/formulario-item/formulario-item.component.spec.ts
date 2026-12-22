import { ComponentFixture, TestBed, discardPeriodicTasks, fakeAsync, tick } from '@angular/core/testing';
import { NonNullableFormBuilder } from '@angular/forms';
import { provideNoopAnimations } from '@angular/platform-browser/animations';
import { of } from 'rxjs';

import { crearValorCatalogo } from '../../../../testing/fabricas';
import { FormularioItem, crearFormularioItem } from '../../reglas/formulario-item';
import { FormularioItemComponent } from './formulario-item.component';

describe('FormularioItemComponent: sugerencias del catálogo (CU-02.2)', () => {
  const sugerida = crearValorCatalogo({ id: 7, nombre: 'Manguera hidráulica', unidad_medida: 4 });
  let buscar: jasmine.Spy;
  let formulario: FormularioItem;
  let fixture: ComponentFixture<FormularioItemComponent>;

  beforeEach(() => {
    TestBed.configureTestingModule({
      imports: [FormularioItemComponent],
      providers: [provideNoopAnimations()],
    });
    buscar = jasmine.createSpy('buscar').and.returnValue(of([sugerida]));
    formulario = crearFormularioItem(TestBed.inject(NonNullableFormBuilder));
    fixture = TestBed.createComponent(FormularioItemComponent);
    fixture.componentRef.setInput('formulario', formulario);
    fixture.componentRef.setInput('unidades', [crearValorCatalogo({ id: 4 })]);
    fixture.componentRef.setInput('categorias', []);
    fixture.componentRef.setInput('buscarDescripciones', buscar);
  });

  function teclear(texto: string): HTMLElement[] {
    fixture.detectChanges();
    tick();
    const campo: HTMLInputElement = fixture.nativeElement.querySelector('[data-prueba="descripcion"]');
    campo.dispatchEvent(new Event('focusin'));
    campo.value = texto;
    campo.dispatchEvent(new Event('input'));
    fixture.detectChanges();
    tick(300);
    fixture.detectChanges();
    return Array.from(document.querySelectorAll<HTMLElement>('mat-option'));
  }

  it('sugiere desde la tercera letra (HU02 CA2.1)', fakeAsync(() => {
    teclear('ma');
    expect(buscar).not.toHaveBeenCalled();

    expect(teclear('man').map((opcion) => opcion.textContent?.trim())).toEqual(['Manguera hidráulica']);
    expect(buscar).toHaveBeenCalledWith('man');
    discardPeriodicTasks();
  }));

  it('al elegir una sugerencia completa la descripción y su unidad (HU02 CA2.2)', fakeAsync(() => {
    teclear('man')[0].click();
    fixture.detectChanges();
    tick(300);

    expect(formulario.controls.descripcion.value).toBe('Manguera hidráulica');
    expect(formulario.controls.unidad_medida.value).toBe(4);
    discardPeriodicTasks();
  }));

  it('sin coincidencias se escribe libremente (HU02 CA2.3)', fakeAsync(() => {
    buscar.and.returnValue(of([]));

    expect(teclear('faja rara').length).toBe(0);
    expect(formulario.controls.descripcion.value).toBe('faja rara');
    expect(formulario.controls.descripcion.valid).toBeTrue();
    discardPeriodicTasks();
  }));
});
