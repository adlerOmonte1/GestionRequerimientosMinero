import { FormControl, Validators } from '@angular/forms';

import { ErrorCampoPipe } from './error-campo.pipe';
import { EtiquetaRolPipe } from './etiqueta-rol.pipe';
import { FechaLimaPipe } from './fecha-lima.pipe';

describe('Pipes de formato', () => {
  it('etiquetaRol escribe el perfil como lo ve el usuario (D05 §5.1)', () => {
    const pipe = new EtiquetaRolPipe();

    expect(pipe.transform('UNIDAD_MINERA')).toBe('Unidad minera');
    expect(pipe.transform('OFICINA')).toBe('Oficina');
    expect(pipe.transform(null)).toBe('—');
  });

  it('fechaLima muestra la fecha con la hora de Lima (CG7)', () => {
    const pipe = new FechaLimaPipe();

    expect(pipe.transform('2026-12-12T15:30:00Z')).toBe('12/12/2026 10:30');
    expect(pipe.transform(null)).toBe('—');
  });

  it('errorCampo muestra el texto del error del control', () => {
    const control = new FormControl('', Validators.required);

    expect(new ErrorCampoPipe().transform(control)).toBe('Campo obligatorio');
    expect(new ErrorCampoPipe().transform(null)).toBeNull();
  });
});
