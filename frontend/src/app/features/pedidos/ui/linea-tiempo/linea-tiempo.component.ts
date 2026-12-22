import { ChangeDetectionStrategy, Component, computed, input } from '@angular/core';

import { EntradaDeLineaDeTiempo } from '@models/pedido.model';
import { convertirEnPaso } from '../../reglas/presentacion-item';

/** «Cada cambio con fecha, hora y responsable» (W08, CU-09.2). Lo más reciente, arriba. */
@Component({
  selector: 'app-linea-tiempo',
  standalone: true,
  changeDetection: ChangeDetectionStrategy.OnPush,
  templateUrl: './linea-tiempo.component.html',
})
export class LineaTiempoComponent {
  readonly entradas = input.required<readonly EntradaDeLineaDeTiempo[]>();

  protected readonly pasos = computed(() => this.entradas().map(convertirEnPaso));
}
