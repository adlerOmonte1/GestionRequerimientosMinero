import { ChangeDetectionStrategy, Component, computed, input, output } from '@angular/core';
import { MatButtonModule } from '@angular/material/button';
import { MatIconModule } from '@angular/material/icon';

import { ConsultaDeItem, ItemPedido } from '@models/pedido.model';

/** Una pregunta de la oficina con el ítem sobre el que se hizo. */
interface PreguntaSobreItem {
  item: ItemPedido;
  consulta: ConsultaDeItem;
  sePuedeResponder: boolean;
}

/** La tarjeta «Consultas» de la W08 (CU-02.7). */
@Component({
  selector: 'app-lista-consultas',
  standalone: true,
  imports: [MatButtonModule, MatIconModule],
  changeDetection: ChangeDetectionStrategy.OnPush,
  templateUrl: './lista-consultas.component.html',
})
export class ListaConsultasComponent {
  readonly items = input.required<readonly ItemPedido[]>();

  readonly responder = output<ItemPedido>();

  protected readonly preguntas = computed(() => {
    const preguntas: PreguntaSobreItem[] = [];
    for (const item of this.items()) {
      for (const consulta of item.consultas) {
        const sinResponder = consulta.respuesta === null;
        preguntas.push({ item, consulta, sePuedeResponder: sinResponder && item.acciones.puede_responder });
      }
    }
    return preguntas;
  });
}
