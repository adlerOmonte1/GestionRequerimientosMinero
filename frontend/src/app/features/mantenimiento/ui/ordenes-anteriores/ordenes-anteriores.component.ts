import { ChangeDetectionStrategy, Component, input } from '@angular/core';
import { RouterLink } from '@angular/router';

import { InsigniaEstadoComponent } from '@shared/components/insignia-estado/insignia-estado.component';
import { OrdenAnterior } from '../../reglas/presentacion-detalle-orden';

/** «Órdenes anteriores del equipo» de la W24 (CU-07.8 CA8.3). */
@Component({
  selector: 'app-ordenes-anteriores',
  standalone: true,
  imports: [RouterLink, InsigniaEstadoComponent],
  changeDetection: ChangeDetectionStrategy.OnPush,
  templateUrl: './ordenes-anteriores.component.html',
})
export class OrdenesAnterioresComponent {
  readonly ordenes = input.required<readonly OrdenAnterior[]>();
}
