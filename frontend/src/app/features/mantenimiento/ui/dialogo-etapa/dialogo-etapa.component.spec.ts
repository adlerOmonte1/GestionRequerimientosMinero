import { TestBed } from '@angular/core/testing';
import { MAT_DIALOG_DATA, MatDialogRef } from '@angular/material/dialog';
import { provideNoopAnimations } from '@angular/platform-browser/animations';
import { of } from 'rxjs';

import { estabilizar } from '../../../../testing/estabilizar';
import { DialogoEtapaComponent } from './dialogo-etapa.component';
import { PEDIDO_POR_ETAPA } from './que-se-pide';

describe('DialogoEtapaComponent (CU-07.2 y CU-07.3)', () => {
  let guardar: jasmine.Spy;

  function montar(accion: 'entregar_al_taller' | 'no_requiere_taller') {
    guardar = jasmine.createSpy('guardar').and.returnValue(of({}));
    const contenido = {
      titulo: PEDIDO_POR_ETAPA[accion].titulo,
      subtitulo: 'MAN-2026-00009 · Generador 5 kW',
      accion,
      pide: PEDIDO_POR_ETAPA[accion],
      talleres: [],
      personas: [],
      registrarTaller: () => of({ id: 2, nombre: 'Bobinados', activo: true }),
      guardar,
    };
    TestBed.configureTestingModule({
      imports: [DialogoEtapaComponent],
      providers: [
        provideNoopAnimations(),
        { provide: MAT_DIALOG_DATA, useValue: contenido },
        { provide: MatDialogRef, useValue: jasmine.createSpyObj('MatDialogRef', ['close']) },
      ],
    });
    const fixture = TestBed.createComponent(DialogoEtapaComponent);
    estabilizar(fixture);
    const raiz = fixture.nativeElement as HTMLElement;
    const escribir = (prueba: string, texto: string) => {
      const campo = raiz.querySelector<HTMLInputElement>(`[data-prueba="${prueba}"]`)!;
      campo.value = texto;
      campo.dispatchEvent(new Event('input'));
      estabilizar(fixture);
    };
    const tocar = (prueba: string) => {
      raiz.querySelector<HTMLButtonElement>(`[data-prueba="${prueba}"]`)!.click();
      estabilizar(fixture);
    };
    return { raiz, escribir, tocar };
  }

  it('entregar al taller exige el taller y el responsable (HU07 CA3.3, CA5.2)', () => {
    const { raiz, tocar } = montar('entregar_al_taller');

    tocar('guardar');

    expect(guardar).not.toHaveBeenCalled();
    expect(raiz.textContent).toContain('Indique quién se hace responsable');
  });

  it('el taller nuevo queda elegido y el tercero sirve de responsable (HU07 CA3.2, CA5.1)', () => {
    const { escribir, tocar } = montar('entregar_al_taller');

    tocar('taller-nuevo');
    escribir('taller-nombre', 'Bobinados');
    tocar('taller-agregar');
    escribir('tercero', 'Juan el taxista');
    tocar('guardar');

    expect(guardar).toHaveBeenCalledOnceWith({
      evento: 'entregar_al_taller',
      comentario: null,
      taller_externo: 2,
      responsable: null,
      responsable_tercero: 'Juan el taxista',
    });
  });

  it('no requiere taller exige el comentario (HU07 CA2.3)', () => {
    const { escribir, tocar } = montar('no_requiere_taller');

    tocar('guardar');
    expect(guardar).not.toHaveBeenCalled();
    escribir('comentario', 'Se arregla en almacén');
    tocar('guardar');

    expect(guardar).toHaveBeenCalledOnceWith({
      evento: 'no_requiere_taller',
      comentario: 'Se arregla en almacén',
      taller_externo: null,
    });
  });
});
