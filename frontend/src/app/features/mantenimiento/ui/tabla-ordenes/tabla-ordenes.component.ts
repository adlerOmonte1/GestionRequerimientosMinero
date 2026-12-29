import { ChangeDetectionStrategy, Component, input } from '@angular/core';
import { MatTableModule } from '@angular/material/table';
import { RouterLink } from '@angular/router';

import { InsigniaEstadoComponent } from '@shared/components/insignia-estado/insignia-estado.component';
import { FilaDeOrden } from '../../reglas/presentacion-orden';

/** La tabla de la W22; en el teléfono y la tableta, cada orden es una tarjeta. */
@Component({
  selector: 'app-tabla-ordenes',
  standalone: true,
  imports: [MatTableModule, RouterLink, InsigniaEstadoComponent],
  changeDetection: ChangeDetectionStrategy.OnPush,
  templateUrl: './tabla-ordenes.component.html',
})
export class TablaOrdenesComponent {
  readonly filas = input.required<FilaDeOrden[]>();

  protected readonly columnas = ['codigo', 'equipo', 'falla', 'reportado', 'detiene', 'fuera', 'estado'];
}
