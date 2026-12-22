import { ChangeDetectionStrategy, Component, computed, input } from '@angular/core';
import { ReactiveFormsModule } from '@angular/forms';
import { MatFormFieldModule } from '@angular/material/form-field';
import { MatInputModule } from '@angular/material/input';
import { MatSelectModule } from '@angular/material/select';

import { OpcionDeDecision } from '@models/atencion.model';
import { ValorCatalogo } from '@models/catalogo.model';
import { Persona } from '@models/usuario.model';
import { CAMPOS_DE_OPCION, FormularioDecision } from '../../reglas/formulario-decision';
import { SelectorResponsablesComponent } from '../selector-responsables/selector-responsables.component';

/** Lo que pide la decisión elegida (W10): los campos cambian según la opción (CA1.5). */
@Component({
  selector: 'app-campos-decision',
  standalone: true,
  imports: [
    ReactiveFormsModule,
    MatFormFieldModule,
    MatInputModule,
    MatSelectModule,
    SelectorResponsablesComponent,
  ],
  changeDetection: ChangeDetectionStrategy.OnPush,
  templateUrl: './campos-decision.component.html',
})
export class CamposDecisionComponent {
  readonly formulario = input.required<FormularioDecision>();
  readonly opcion = input.required<OpcionDeDecision | null>();
  readonly personas = input.required<readonly Persona[]>();
  readonly motivos = input.required<readonly ValorCatalogo[]>();
  /** El primer día al que se puede postergar (CA6.2). */
  readonly manana = input.required<string>();

  protected readonly campos = computed(() => {
    const opcion = this.opcion();
    return opcion ? CAMPOS_DE_OPCION[opcion] : null;
  });
}
