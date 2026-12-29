import { ChangeDetectionStrategy, Component, input } from '@angular/core';

import { Barra } from '../../reglas/presentacion-indicadores';

/**
 * Barras horizontales con su cifra: «Pedidos por estado» y «I7 por etapa». El largo llega calculado.
 * Con `enLinea`, etiqueta, barra y cifra van en una fila (W27); sin él, la barra va debajo (W04).
 */
@Component({
  selector: 'app-barras-de-cantidad',
  standalone: true,
  changeDetection: ChangeDetectionStrategy.OnPush,
  templateUrl: './barras-de-cantidad.component.html',
})
export class BarrasDeCantidadComponent {
  readonly barras = input.required<readonly Barra[]>();
  readonly enLinea = input(false);
}
