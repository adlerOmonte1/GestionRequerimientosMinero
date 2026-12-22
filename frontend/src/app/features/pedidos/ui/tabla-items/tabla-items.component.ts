import { ChangeDetectionStrategy, Component, computed, input, output } from '@angular/core';
import { MatButtonModule } from '@angular/material/button';
import { MatIconModule } from '@angular/material/icon';
import { MatTableModule } from '@angular/material/table';

import { ETIQUETA_ESTADO_ITEM, ItemPedido } from '@models/pedido.model';
import { InsigniaEstadoComponent } from '@shared/components/insignia-estado/insignia-estado.component';
import {
  escribirCantidadConUnidad,
  escribirDecisionDelItem,
  escribirDetalleDelItem,
} from '../../reglas/presentacion-item';
import { TONO_ESTADO_ITEM } from '../../reglas/presentacion-pedido';

/** Los ítems del pedido, con su estado y las acciones que este usuario puede hacer (W08). */
@Component({
  selector: 'app-tabla-items',
  standalone: true,
  imports: [MatButtonModule, MatIconModule, MatTableModule, InsigniaEstadoComponent],
  changeDetection: ChangeDetectionStrategy.OnPush,
  templateUrl: './tabla-items.component.html',
})
export class TablaItemsComponent {
  readonly items = input.required<readonly ItemPedido[]>();

  readonly abrir = output<ItemPedido>();
  readonly responder = output<ItemPedido>();
  readonly editar = output<ItemPedido>();
  readonly anular = output<ItemPedido>();

  protected readonly columnas = ['numero', 'descripcion', 'cantidad', 'estado', 'decision', 'acciones'];

  protected readonly filas = computed(() =>
    this.items().map((item) => ({
      item,
      detalle: escribirDetalleDelItem(item),
      cantidad: escribirCantidadConUnidad(item),
      estado: ETIQUETA_ESTADO_ITEM[item.estado],
      tono: TONO_ESTADO_ITEM[item.estado],
      decision: escribirDecisionDelItem(item),
    })),
  );
}
