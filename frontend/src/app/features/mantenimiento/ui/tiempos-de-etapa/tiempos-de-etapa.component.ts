import { ChangeDetectionStrategy, Component, input } from '@angular/core';

import { CajaDeEtapa } from '../../reglas/presentacion-detalle-orden';

/** «Tiempo en cada etapa» de la W24 (CU-07.7): la etapa en curso, resaltada. */
@Component({
  selector: 'app-tiempos-de-etapa',
  standalone: true,
  changeDetection: ChangeDetectionStrategy.OnPush,
  templateUrl: './tiempos-de-etapa.component.html',
})
export class TiemposDeEtapaComponent {
  readonly cajas = input.required<readonly CajaDeEtapa[]>();
}
