import { ChangeDetectionStrategy, Component, input } from '@angular/core';
import { ReactiveFormsModule } from '@angular/forms';
import { MatCheckboxModule } from '@angular/material/checkbox';

import { GrupoDePedido } from '../../reglas/formulario-despacho';

/** «Ítems en almacén» de la W16: se marcan y, si hace falta, se envía menos de lo que hay. */
@Component({
  selector: 'app-items-en-almacen',
  standalone: true,
  imports: [ReactiveFormsModule, MatCheckboxModule],
  changeDetection: ChangeDetectionStrategy.OnPush,
  templateUrl: './items-en-almacen.component.html',
})
export class ItemsEnAlmacenComponent {
  readonly grupos = input.required<GrupoDePedido[]>();
  /** Las notas del saldo que queda (HU05 CA2.3). */
  readonly notas = input<string[]>([]);
}
