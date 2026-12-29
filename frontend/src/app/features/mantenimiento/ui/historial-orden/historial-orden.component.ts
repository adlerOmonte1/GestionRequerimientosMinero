import { ChangeDetectionStrategy, Component, input } from '@angular/core';

import { PasoDeOrden } from '../../reglas/presentacion-detalle-orden';

/** El historial de la W24: cada estado con quién lo tuvo y cuándo (CU-07.2 CA2.5). */
@Component({
  selector: 'app-historial-orden',
  standalone: true,
  changeDetection: ChangeDetectionStrategy.OnPush,
  templateUrl: './historial-orden.component.html',
})
export class HistorialOrdenComponent {
  readonly pasos = input.required<readonly PasoDeOrden[]>();
}
