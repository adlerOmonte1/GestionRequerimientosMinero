import { ChangeDetectionStrategy, Component, input } from '@angular/core';

/** Franja «Sin conexión» visible en todas las pantallas (D05 §8.6). */
@Component({
  selector: 'app-franja-conexion',
  standalone: true,
  changeDetection: ChangeDetectionStrategy.OnPush,
  templateUrl: './franja-conexion.component.html',
  styleUrl: './franja-conexion.component.scss',
})
export class FranjaConexionComponent {
  readonly enLinea = input.required<boolean>();
}
