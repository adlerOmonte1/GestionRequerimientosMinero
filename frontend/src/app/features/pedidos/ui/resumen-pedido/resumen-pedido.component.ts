import { ChangeDetectionStrategy, Component, input } from '@angular/core';
import { MatIconModule } from '@angular/material/icon';

import { InsigniaEstadoComponent } from '@shared/components/insignia-estado/insignia-estado.component';
import { ResumenDelPedido } from '../../reglas/presentacion-detalle';

/** La cabecera de la W08: avisos de urgencia o anulación, el estado y los datos del pedido. */
@Component({
  selector: 'app-resumen-pedido',
  standalone: true,
  imports: [MatIconModule, InsigniaEstadoComponent],
  changeDetection: ChangeDetectionStrategy.OnPush,
  templateUrl: './resumen-pedido.component.html',
})
export class ResumenPedidoComponent {
  readonly resumen = input.required<ResumenDelPedido>();
  readonly observacion = input<string | null>(null);
}
