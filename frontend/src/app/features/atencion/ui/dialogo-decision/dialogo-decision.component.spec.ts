import { TestBed } from '@angular/core/testing';
import { MAT_DIALOG_DATA, MatDialogRef } from '@angular/material/dialog';
import { provideNoopAnimations } from '@angular/platform-browser/animations';
import { of } from 'rxjs';

import { estabilizar } from '../../../../testing/estabilizar';
import { DatosDialogoDecision, DialogoDecisionComponent } from './dialogo-decision.component';

describe('DialogoDecisionComponent (W10, CU-04.1)', () => {
  let guardar: jasmine.Spy;

  function montar(decisiones: string[]) {
    guardar = jasmine.createSpy('guardar').and.returnValue(of({}));
    const contenido: DatosDialogoDecision = {
      titulo: 'Decidir la atención',
      subtitulo: 'Tubo PVC · 10 unidad · PED-2026-00041',
      decisiones,
      cantidad: '10.000',
      personas: [{ id: 4, nombre: 'Luis Huamán', cargo: 'Almacenero', rol: 'OFICINA' }],
      motivos: [],
      manana: '2026-12-16',
      guardar,
    };
    TestBed.configureTestingModule({
      imports: [DialogoDecisionComponent],
      providers: [
        provideNoopAnimations(),
        { provide: MAT_DIALOG_DATA, useValue: contenido },
        { provide: MatDialogRef, useValue: jasmine.createSpyObj('MatDialogRef', ['close']) },
      ],
    });
    const fixture = TestBed.createComponent(DialogoDecisionComponent);
    estabilizar(fixture);
    const raiz = fixture.nativeElement as HTMLElement;
    const elegir = (selector: string) => {
      raiz.querySelector<HTMLInputElement>(selector)!.click();
      estabilizar(fixture);
    };
    return { raiz, elegir };
  }

  it('ofrece solo las decisiones que admite el estado del ítem (HU04 CA1.9)', () => {
    const { raiz } = montar(['COMPRAR', 'CONSULTAR']);
    const nombres = Array.from(raiz.querySelectorAll('.opcion-tarjeta__nombre')).map((nombre) =>
      nombre.textContent?.trim(),
    );

    expect(nombres).toEqual(['Comprar', 'Consultar']);
  });

  it('al comprar pide responsables y los envía (HU04 CA1.1)', () => {
    const { raiz, elegir } = montar(['COMPRAR']);

    elegir('input[type="radio"]');
    elegir('[data-prueba="responsable"]');
    elegir('[data-prueba="guardar"]');

    expect(raiz.textContent).toContain('Luis Huamán');
    expect(guardar).toHaveBeenCalledOnceWith({ opcion: 'COMPRAR', responsables: [4] });
  });

  it('sin decisión elegida no guarda y lo dice (HU04 CA1.5)', () => {
    const { raiz, elegir } = montar(['COMPRAR']);

    elegir('[data-prueba="guardar"]');

    expect(raiz.textContent).toContain('Elija una decisión.');
    expect(guardar).not.toHaveBeenCalled();
  });

  it('al elegir «Parcial» muestra las dos partes (HU04 CA4.1)', () => {
    const { raiz, elegir } = montar(['PARCIAL']);

    elegir('input[type="radio"]');

    expect(raiz.querySelector('[data-prueba="primera-parte"]')).not.toBeNull();
    expect(raiz.querySelector('[data-prueba="segunda-parte"]')).not.toBeNull();
  });
});
