import { ChangeDetectionStrategy, Component, input } from '@angular/core';
import { MatTableModule } from '@angular/material/table';
import { RouterLink } from '@angular/router';

import { InsigniaEstadoComponent } from '@shared/components/insignia-estado/insignia-estado.component';
import { FilaPedido } from '@shared/utils/presentacion-pedido';

/** La tabla de la W07; en el teléfono, cada pedido es una tarjeta. */
@Component({
  selector: 'app-tabla-pedidos',
  standalone: true,
  imports: [MatTableModule, RouterLink, InsigniaEstadoComponent],
  changeDetection: ChangeDetectionStrategy.OnPush,
  templateUrl: './tabla-pedidos.component.html',
})
export class TablaPedidosComponent {
  readonly filas = input.required<FilaPedido[]>();

  protected readonly columnas = [
    'codigo',
    'solicitante',
    'tipo',
    'creado',
    'seNecesita',
    'items',
    'lectura',
    'estado',
  ];
}
