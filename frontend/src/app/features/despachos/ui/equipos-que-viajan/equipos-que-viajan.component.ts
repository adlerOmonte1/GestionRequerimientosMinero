import { ChangeDetectionStrategy, Component, input, output } from '@angular/core';
import { MatCheckboxModule } from '@angular/material/checkbox';

import { EquipoEnEspera } from '../../reglas/formulario-despacho';

/** «Equipos que viajan» de la W16 (HU07 CA4.1). */
@Component({
  selector: 'app-equipos-que-viajan',
  standalone: true,
  imports: [MatCheckboxModule],
  changeDetection: ChangeDetectionStrategy.OnPush,
  templateUrl: './equipos-que-viajan.component.html',
})
export class EquiposQueViajanComponent {
  readonly equipos = input.required<EquipoEnEspera[]>();
  /** Los códigos de las órdenes marcadas. */
  readonly elegidos = input.required<ReadonlySet<string>>();

  readonly marcar = output<{ orden: string; marcado: boolean }>();
}
