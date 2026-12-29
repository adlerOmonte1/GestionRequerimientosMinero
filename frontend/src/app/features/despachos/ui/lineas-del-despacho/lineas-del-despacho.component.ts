import { ChangeDetectionStrategy, Component, input, output } from '@angular/core';
import { MatButtonModule } from '@angular/material/button';
import { MatIconModule } from '@angular/material/icon';
import { MatTableModule } from '@angular/material/table';
import { RouterLink } from '@angular/router';

import { InsigniaEstadoComponent } from '@shared/components/insignia-estado/insignia-estado.component';
import { FilaDeEquipoEnViaje, FilaDeItemEnViaje } from '../../reglas/presentacion-despacho';

/** Las tarjetas «Ítems» y «Equipos» de la W18. */
@Component({
  selector: 'app-lineas-del-despacho',
  standalone: true,
  imports: [MatButtonModule, MatIconModule, MatTableModule, RouterLink, InsigniaEstadoComponent],
  changeDetection: ChangeDetectionStrategy.OnPush,
  templateUrl: './lineas-del-despacho.component.html',
})
export class LineasDelDespachoComponent {
  readonly items = input.required<FilaDeItemEnViaje[]>();
  readonly equipos = input.required<FilaDeEquipoEnViaje[]>();

  /** El id del ítem observado que se vuelve a pedir (CU-06.3). */
  readonly reponer = output<FilaDeItemEnViaje>();

  protected readonly columnas = ['item', 'pedido', 'cantidad', 'estado'];
}
