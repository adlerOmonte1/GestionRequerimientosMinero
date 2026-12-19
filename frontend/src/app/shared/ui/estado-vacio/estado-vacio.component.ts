import { ChangeDetectionStrategy, Component, input } from '@angular/core';

/** Lo que se ve cuando una lista no tiene filas (D05 §8.6): un mensaje que explica, no un espacio en blanco. */
@Component({
  selector: 'app-estado-vacio',
  standalone: true,
  changeDetection: ChangeDetectionStrategy.OnPush,
  templateUrl: './estado-vacio.component.html',
  styleUrl: './estado-vacio.component.scss',
})
export class EstadoVacioComponent {
  readonly mensaje = input.required<string>();
}
