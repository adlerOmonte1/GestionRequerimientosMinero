import { ChangeDetectionStrategy, Component, input } from '@angular/core';
import { ReactiveFormsModule } from '@angular/forms';
import { MatFormFieldModule } from '@angular/material/form-field';
import { MatInputModule } from '@angular/material/input';
import { MatSelectModule } from '@angular/material/select';

import { Persona } from '@models/usuario.model';
import { FormularioDeResponsable } from './formulario-responsable';

/** Los dos campos de responsable de una etapa o de una baja. */
@Component({
  selector: 'app-campos-responsable',
  standalone: true,
  imports: [ReactiveFormsModule, MatFormFieldModule, MatInputModule, MatSelectModule],
  changeDetection: ChangeDetectionStrategy.OnPush,
  templateUrl: './campos-responsable.component.html',
})
export class CamposResponsableComponent {
  readonly formulario = input.required<FormularioDeResponsable>();
  readonly personas = input.required<readonly Persona[]>();
  /** Al intentar guardar se vuelve a pintar y aparece el error (`OnPush`). */
  readonly intentos = input(0);

  /** Solo después de intentar guardar, para no avisar antes de que la persona escriba. */
  protected faltaElResponsable(): boolean {
    return this.intentos() > 0 && this.formulario().hasError('sinResponsable');
  }
}
