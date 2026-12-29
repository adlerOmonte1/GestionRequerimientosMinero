import { ChangeDetectionStrategy, Component, input } from '@angular/core';
import { MatIconModule } from '@angular/material/icon';

import { TarjetaDeIndicador } from '../../reglas/presentacion-indicadores';

/** Las cifras de la W04 y la W27: icono y nombre, el valor grande y qué significa. Presentacional. */
@Component({
  selector: 'app-tarjetas-de-indicador',
  standalone: true,
  imports: [MatIconModule],
  changeDetection: ChangeDetectionStrategy.OnPush,
  templateUrl: './tarjetas-de-indicador.component.html',
})
export class TarjetasDeIndicadorComponent {
  readonly tarjetas = input.required<readonly TarjetaDeIndicador[]>();
}
