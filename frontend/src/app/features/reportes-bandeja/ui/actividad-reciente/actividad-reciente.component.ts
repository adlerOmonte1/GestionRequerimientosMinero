import { ChangeDetectionStrategy, Component, input } from '@angular/core';

import { Actividad } from '../../reglas/actividad';

/** Los últimos movimientos del proceso como línea de tiempo (W04). Presentacional. */
@Component({
  selector: 'app-actividad-reciente',
  standalone: true,
  changeDetection: ChangeDetectionStrategy.OnPush,
  templateUrl: './actividad-reciente.component.html',
})
export class ActividadRecienteComponent {
  readonly actividades = input.required<readonly Actividad[]>();
}
