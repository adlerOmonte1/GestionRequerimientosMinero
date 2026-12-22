import { ChangeDetectionStrategy, Component, input } from '@angular/core';
import { RouterLink } from '@angular/router';

import { InsigniaEstadoComponent } from '@shared/components/insignia-estado/insignia-estado.component';
import { FilaPendiente } from '../../reglas/presentacion-bandeja';

/** Una lista de pendientes, cada uno con el enlace a su pedido (W03 y W11). */
@Component({
  selector: 'app-lista-pendientes',
  standalone: true,
  imports: [RouterLink, InsigniaEstadoComponent],
  changeDetection: ChangeDetectionStrategy.OnPush,
  templateUrl: './lista-pendientes.component.html',
})
export class ListaPendientesComponent {
  readonly filas = input.required<readonly FilaPendiente[]>();
  readonly mensajeVacio = input('Nada pendiente.');
}
