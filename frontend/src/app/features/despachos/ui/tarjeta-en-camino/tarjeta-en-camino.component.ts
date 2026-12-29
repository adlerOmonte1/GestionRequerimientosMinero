import { ChangeDetectionStrategy, Component, input, output } from '@angular/core';
import { MatButtonModule } from '@angular/material/button';
import { MatIconModule } from '@angular/material/icon';
import { RouterLink } from '@angular/router';

import { TarjetaEnCamino } from '../../reglas/presentacion-recepcion';

/** Un despacho que viene en camino, con su carga a la vista (W19). */
@Component({
  selector: 'app-tarjeta-en-camino',
  standalone: true,
  imports: [MatButtonModule, MatIconModule, RouterLink],
  changeDetection: ChangeDetectionStrategy.OnPush,
  templateUrl: './tarjeta-en-camino.component.html',
})
export class TarjetaEnCaminoComponent {
  readonly tarjeta = input.required<TarjetaEnCamino>();

  readonly verGuia = output<void>();
  readonly confirmar = output<void>();
}
